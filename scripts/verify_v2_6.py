#!/usr/bin/env python3
"""Comprehensive local verification suite for K-Cert Hub v2.6.0."""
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

    # 1. Check bank files
    bank_files = [
        p for p in sorted(BANKS_DIR.glob("*.json")) if p.name not in ("manifest.json", "search_index.json")
    ]
    assert len(bank_files) == 215, f"Expected 215 bank files, got {len(bank_files)}"

    seen_bank_qids: set[str] = set()
    bank_q_total = 0
    for bf in bank_files:
        data = json.loads(bf.read_text(encoding="utf-8"))
        cid = data["meta"]["cert_id"]
        mode = data["meta"]["question_mode"]
        qs = data["questions"]
        assert data["meta"]["question_count"] == len(qs), f"{cid}: meta count mismatch"
        assert len(qs) >= 15, f"{cid}: suspiciously few questions ({len(qs)})"
        bank_q_total += len(qs)

        for q in qs:
            qid = q["qid"]
            assert qid not in seen_bank_qids, f"Duplicate bank qid: {qid}"
            seen_bank_qids.add(qid)
            stem = q["stem"]
            assert stem and len(stem.strip()) >= 4, f"{cid}/{qid}: empty stem"
            assert "<img" not in stem.lower() and "<svg" not in stem.lower(), f"{cid}/{qid}: visual tag in stem"
            if mode == "mcq4":
                opts = q["options"]
                assert isinstance(opts, list) and len(opts) == 4, f"{cid}/{qid}: invalid options"
                assert all(isinstance(o, str) and len(o.strip()) >= 1 for o in opts), f"{cid}/{qid}: empty option"
                assert all("<img" not in o.lower() for o in opts), f"{cid}/{qid}: img tag in options"
                assert q["answer"] in (1, 2, 3, 4), f"{cid}/{qid}: invalid answer {q['answer']}"
                expl = q.get("explanation", "")
                assert "<img" not in expl.lower(), f"{cid}/{qid}: img tag in explanation"

    # 2. Zero regression on baseline gunsys + flagship certs
    for mid, cid in collect_national_exams.GUNSYS_TO_CERT_ID.items():
        assert cid in manifest["certs"], f"Baseline gunsys cert missing: {cid} ({mid})"
    for fid in ("itpe", "eip", "isec", "bda"):
        assert fid in manifest["certs"] and manifest["certs"][fid].get("is_flagship"), f"Flagship missing: {fid}"

    # 3. Manifest & Catalog parity
    assert manifest["meta"]["total_certs"] == 219, f"Unexpected manifest total_certs: {manifest['meta']['total_certs']}"
    assert catalog["meta"]["total_items"] == 245, f"Unexpected catalog total_items: {catalog['meta']['total_items']}"
    assert catalog["meta"]["live_rdb_items"] == 219, f"Unexpected catalog live: {catalog['meta']['live_rdb_items']}"
    assert hub["meta"]["version"] == "2.6.0", f"hub_catalog version mismatch: {hub['meta']['version']}"

    # 4. SQLite DB integrity & parity
    conn = sqlite3.connect(DB_PATH)
    chk = conn.execute("PRAGMA integrity_check").fetchone()[0]
    assert chk == "ok", f"DB integrity failed: {chk}"
    cols = [r[1] for r in conn.execute("PRAGMA table_info(questions)").fetchall()]
    assert "explanation" in cols, "questions table missing explanation column"
    db_certs = conn.execute("SELECT COUNT(*) FROM certifications").fetchone()[0]
    db_qs = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    conn.close()
    assert db_certs == manifest["meta"]["total_certs"], f"DB certs {db_certs} != manifest {manifest['meta']['total_certs']}"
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
    assert "natSearchIndex.format === 'v2'" in idx_html, "index.html missing v2 unpacker"
    assert "219종 Live" in idx_html, "index.html missing 219 Live copy"
    assert "hasAccuracy" in nat_html and "💡 핵심 해설" in nat_html, "national player missing accuracy/explanation upgrades"

    print(
        f"PASS v2.6.0 verification:\n"
        f"  Banks: {len(bank_files)} files / {bank_q_total:,} Qs (0 errors, 0 img tags, 0 duplicate qids)\n"
        f"  Manifest & DB: {db_certs} certs / {db_qs:,} Qs (PRAGMA integrity_check=ok)\n"
        f"  Catalog: {catalog['meta']['live_rdb_items']} / {catalog['meta']['total_items']} Live\n"
        f"  search_index.json (v2): {len(rows):,} rows, {sz_kb:.0f} KB ({len(certs_tbl)} certs, {len(rounds_tbl)} rounds)\n"
        f"  Frontend: index.html + certs/national/index.html light mode & v2 features verified"
    )


if __name__ == "__main__":
    main()
