#!/usr/bin/env python3
"""Comprehensive local verification suite for K-Cert Hub v2.7.0 (245/245 Live)."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import collect_national_exams

ROOT = SCRIPTS_DIR.parent
BANKS_DIR = ROOT / "data" / "national_banks"
MANIFEST_PATH = BANKS_DIR / "manifest.json"
SEARCH_INDEX_PATH = BANKS_DIR / "search_index.json"
CATALOG_PATH = ROOT / "data" / "national_certs.json"
DB_PATH = ROOT / "data" / "national_exams.db"
HUB_PATH = ROOT / "data" / "hub_catalog.json"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    hub = json.loads(HUB_PATH.read_text(encoding="utf-8"))
    search_idx = json.loads(SEARCH_INDEX_PATH.read_text(encoding="utf-8"))

    # 1. Check all 241 bank JSON files (217 past_exam + 24 syllabus_mock)
    bank_files = [
        p for p in sorted(BANKS_DIR.glob("*.json")) if p.name not in ("manifest.json", "search_index.json")
    ]
    assert len(bank_files) == 241, f"Expected 241 bank files, got {len(bank_files)}"

    seen_bank_qids: set[str] = set()
    bank_q_total = 0
    past_exam_banks = 0
    mock_banks = 0

    for bf in bank_files:
        data = json.loads(bf.read_text(encoding="utf-8"))
        cid = data["meta"]["cert_id"]
        bt = data["meta"].get("bank_type", "past_exam")
        mode = data["meta"]["question_mode"]
        qs = data["questions"]
        assert data["meta"]["question_count"] == len(qs), f"{cid}: meta count mismatch"
        assert len(qs) >= 15, f"{cid}: too few questions ({len(qs)})"
        bank_q_total += len(qs)

        if bt == "syllabus_mock":
            mock_banks += 1
            assert len(qs) >= 20, f"{cid}: syllabus_mock must have >=20 Qs"
        else:
            assert bt == "past_exam", f"{cid}: unexpected bank_type {bt}"
            past_exam_banks += 1

        for q in qs:
            qid = q["qid"]
            assert qid not in seen_bank_qids, f"Duplicate bank qid: {qid}"
            seen_bank_qids.add(qid)
            stem = q["stem"]
            assert stem and len(stem.strip()) >= 4, f"{cid}/{qid}: empty stem"
            assert "<img" not in stem.lower() and "<svg" not in stem.lower(), f"{cid}/{qid}: visual tag in stem"
            expl = q.get("explanation", "")
            assert "<img" not in expl.lower(), f"{cid}/{qid}: img tag in explanation"
            if bt == "syllabus_mock":
                assert expl and len(expl.strip()) >= 10, f"{cid}/{qid}: missing syllabus_mock explanation"
                assert "$" not in stem and "\\" not in stem, f"{cid}/{qid}: leftover LaTeX in stem"
                assert "$" not in expl and "\\" not in expl, f"{cid}/{qid}: leftover LaTeX in expl"

            if mode == "mcq4":
                opts = q["options"]
                assert isinstance(opts, list) and len(opts) == 4, f"{cid}/{qid}: invalid options"
                assert all(isinstance(o, str) and len(o.strip()) >= 1 for o in opts), f"{cid}/{qid}: empty option"
                assert all("<img" not in o.lower() for o in opts), f"{cid}/{qid}: img tag in options"
                assert q["answer"] in (1, 2, 3, 4), f"{cid}/{qid}: invalid answer {q['answer']}"
                if bt == "syllabus_mock":
                    assert len(set(opts)) == 4, f"{cid}/{qid}: duplicate options"
                    assert all("$" not in o and "\\" not in o for o in opts), f"{cid}/{qid}: leftover LaTeX in opts"

    assert past_exam_banks == 217, f"Expected 217 past_exam bank files, got {past_exam_banks}"
    assert mock_banks == 24, f"Expected 24 syllabus_mock bank files, got {mock_banks}"

    # 2. Zero regression on baseline gunsys + renamed print certs + flagships
    for mid, cid in collect_national_exams.GUNSYS_TO_CERT_ID.items():
        assert cid in manifest["certs"], f"Baseline gunsys cert missing: {cid} ({mid})"
    for cid in ("print-eng", "print-ind", "mech-pe", "ic-eng", "rail-eng"):
        assert cid in manifest["certs"] and manifest["certs"][cid]["bank_type"] == "past_exam", f"Missing past_exam: {cid}"
    for fid in ("itpe", "eip", "isec", "bda"):
        assert fid in manifest["certs"] and manifest["certs"][fid].get("is_flagship"), f"Flagship missing: {fid}"

    # 3. Manifest & Catalog 245/245 Live parity
    assert manifest["meta"]["total_certs"] == 245, f"Unexpected manifest total_certs: {manifest['meta']['total_certs']}"
    assert manifest["meta"]["by_bank_type"] == {"past_exam": 221, "syllabus_mock": 24}, manifest["meta"].get("by_bank_type")
    assert catalog["meta"]["total_items"] == 245
    assert catalog["meta"]["live_rdb_items"] == 245, f"Expected 245 live, got {catalog['meta']['live_rdb_items']}"
    assert hub["meta"]["version"] == "2.7.0", f"hub_catalog version mismatch: {hub['meta']['version']}"

    # Every catalog item must have rdb_status == 'live' and bank_type set
    for g in catalog["grades"]:
        for item in g["items"]:
            assert item["rdb_status"] == "live", f"{item['id']} is not live!"
            assert item.get("bank_type") in ("past_exam", "syllabus_mock"), f"{item['id']} missing bank_type"

    # 4. SQLite DB integrity & parity
    conn = sqlite3.connect(DB_PATH)
    chk = conn.execute("PRAGMA integrity_check").fetchone()[0]
    assert chk == "ok", f"DB integrity failed: {chk}"
    cols = [r[1] for r in conn.execute("PRAGMA table_info(questions)").fetchall()]
    assert "explanation" in cols, "questions table missing explanation column"
    db_certs = conn.execute("SELECT COUNT(*) FROM certifications").fetchone()[0]
    db_qs = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    conn.close()
    assert db_certs == 245, f"DB certs {db_certs} != 245"
    assert db_qs == manifest["meta"]["total_questions"], f"DB qs {db_qs} != manifest {manifest['meta']['total_questions']}"

    # 5. Compact v2 search_index verification
    sz_kb = SEARCH_INDEX_PATH.stat().st_size / 1024
    assert sz_kb <= 5.5 * 1024, f"search_index.json too large: {sz_kb:.1f} KB"
    assert search_idx.get("format") == "v2", "search_index missing format=v2"
    certs_tbl = search_idx["certs"]
    rounds_tbl = search_idx["rounds"]
    rows = search_idx["rows"]
    assert len(rows) == bank_q_total, f"search_index rows {len(rows)} != bank_q_total {bank_q_total}"
    for r in rows:
        c_idx, r_idx = r[0], r[1]
        assert 0 <= c_idx < len(certs_tbl), f"Invalid c_idx: {c_idx}"
        assert 0 <= r_idx < len(rounds_tbl), f"Invalid r_idx: {r_idx}"

    # 6. Frontend sanity checks
    idx_html = (ROOT / "index.html").read_text(encoding="utf-8")
    nat_html = (ROOT / "certs" / "national" / "index.html").read_text(encoding="utf-8")
    for name, src in (("index.html", idx_html), ("certs/national/index.html", nat_html)):
        assert '<meta name="color-scheme" content="light" />' in src, f"{name}: missing light color-scheme"
    assert "245종 전 종목 Live" in idx_html, "index.html missing 245 Live copy"
    assert "📘 출제기준 모의" in idx_html, "index.html missing syllabus_mock badge"
    assert "syllabus_mock" in nat_html and "💡 핵심 키워드 · 4단 구상 가이드" in nat_html, "national player missing syllabus_mock PE guide"

    print(
        f"PASS v2.7.0 verification:\n"
        f"  Banks: {len(bank_files)} files ({past_exam_banks} past_exam + {mock_banks} syllabus_mock) / {bank_q_total:,} Qs\n"
        f"  Manifest & DB: {db_certs}/245 certs ({manifest['meta']['by_bank_type']}) / {db_qs:,} Qs (PRAGMA ok)\n"
        f"  search_index.json (v2): {len(rows):,} rows, {sz_kb:.0f} KB\n"
        f"  Frontend: index.html + certs/national/index.html light mode & v2.7 syllabus_mock features verified"
    )


if __name__ == "__main__":
    main()
