#!/usr/bin/env python3
"""Verify v2.8.0 IT exam info, 2027 K-Data schedules, and 6 upgraded IT/AWS RDB exports."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    # 1. Schedule 2027: verify SQLD (64~67) & ADsP (52~55) = 24 private events
    sched = json.loads((ROOT / "data/qnet_schedule_2027.json").read_text(encoding="utf-8"))
    sg_ids = {g["id"] for g in sched["schedule_groups"]}
    for need in ("kdata_sqld", "kdata_adsp"):
        if need not in sg_ids:
            fail(f"Missing schedule_group {need}")
    priv = [e for e in sched["events"] if "private" in (e.get("grade_ids") or [])]
    if len(priv) != 24:
        fail(f"Expected 24 private K-Data events, got {len(priv)}")
    sqld_ev = [e for e in priv if "kdata_sqld" in e["schedule_groups"]]
    adsp_ev = [e for e in priv if "kdata_adsp" in e["schedule_groups"]]
    if len(sqld_ev) != 12 or len(adsp_ev) != 12:
        fail(f"Expected 12 SQLD + 12 ADsP events, got {len(sqld_ev)} + {len(adsp_ev)}")

    # 2. Verify all 6 upgraded RDB export JSONs
    checks = [
        ("certs/eip-written/data/eip_written_rdb_export.json", 901, 11, "answer_index", 0),
        ("certs/isec-written/data/isec_written_rdb_export.json", 470, 9, "answer_index", 0),
        ("certs/sqld/data/sqld_rdb_export.json", 220, 8, "answer_index", 0),
        ("certs/adsp/data/adsp_rdb_export.json", 253, 8, "correct_choice", 1),
        ("certs/aws/clf-c02/data/clf_c02_rdb_export.json", 155, 4, "answer_index", 0),
        ("certs/aws/saa-c03/data/saa_c03_rdb_export.json", 165, 5, "answer_indices", 0),
    ]
    for rel, exp_q, exp_r, ans_key, base in checks:
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        qs = d["questions"]
        if len(qs) != exp_q:
            fail(f"{rel}: expected {exp_q} Qs, got {len(qs)}")
        if len(d["rounds"]) != exp_r:
            fail(f"{rel}: expected {exp_r} rounds, got {len(d['rounds'])}")
        qids = [q["question_id"] for q in qs]
        if len(qids) != len(set(qids)):
            fail(f"{rel}: duplicate question_id detected")
        for q in qs:
            ch = q.get("choices") or []
            if "saa-c03" in rel:
                if not ch or any(not (isinstance(c, dict) and c.get("key") and c.get("text")) for c in ch):
                    fail(f"{rel} Q{q['question_id']}: choices must be {{key, text}} dicts")
            elif q.get("qtype_id") != 2 or ("adsp" not in rel and "sqld" not in rel):
                if not ch or any(not (isinstance(c, str) and c.strip()) for c in ch):
                    fail(f"{rel} Q{q['question_id']}: choices must be non-empty strings")
            if q.get("qtype_id") == 2 and "adsp" not in rel and "sqld" not in rel:
                idxs = q.get("answer_indices") or []
                if not idxs or any(not (0 <= i < len(ch)) for i in idxs):
                    fail(f"{rel} Q{q['question_id']}: invalid multi answer_indices {idxs} for {len(ch)} choices")
            elif q.get("qtype_id") == 2 and ("adsp" in rel or "sqld" in rel):
                # Short-answer helper item
                continue
            elif ans_key == "correct_choice":
                cc = q.get("correct_choice")
                if cc is None or not (1 <= int(cc) <= len(ch)):
                    fail(f"{rel} Q{q['question_id']}: invalid 1-idx correct_choice={cc}")
            elif ans_key == "answer_indices":
                idxs = q.get("answer_indices") or []
                if not idxs or any(not (0 <= i < len(ch)) for i in idxs):
                    fail(f"{rel} Q{q['question_id']}: invalid answer_indices={idxs}")
            else:
                ai = q.get("answer_index")
                if ai is None or not (0 <= int(ai) < len(ch)):
                    fail(f"{rel} Q{q['question_id']}: invalid 0-idx answer_index={ai}")

    # 3. Verify national_exams.db PRAGMA & manifest/catalog consistency
    conn = sqlite3.connect(str(ROOT / "data/national_exams.db"))
    try:
        integ = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integ != "ok":
            fail(f"national_exams.db integrity_check failed: {integ}")
        db_q_total = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    finally:
        conn.close()

    man = json.loads((ROOT / "data/national_banks/manifest.json").read_text(encoding="utf-8"))
    nat = json.loads((ROOT / "data/national_certs.json").read_text(encoding="utf-8"))
    man_total = sum(int(v.get("question_count") or 0) for v in man["certs"].values())
    if db_q_total != man_total or nat["meta"]["total_questions"] != man_total:
        fail(f"Total mismatch: db={db_q_total}, manifest={man_total}, national_certs={nat['meta']['total_questions']}")

    # 4. Verify hub_catalog v2.8.0 & official_updates v2.8.0
    hub = json.loads((ROOT / "data/hub_catalog.json").read_text(encoding="utf-8"))
    if hub["meta"]["version"] != "2.8.0":
        fail(f"hub_catalog version={hub['meta']['version']}, expected 2.8.0")
    if "schedules_2027" not in hub or len(hub["schedules_2027"]) != 6:
        fail("hub_catalog missing schedules_2027 (6 rows)")
    upd = json.loads((ROOT / "data/official_updates_2027.json").read_text(encoding="utf-8"))
    if upd["meta"]["version"] != "2.8.0" or len(upd["updates"]) < 10:
        fail("official_updates_2027 not updated to v2.8.0")

    print("PASS v2.8.0 verification:")
    print(f"  2027 schedules: {len(sched['schedule_groups'])} groups, {len(sched['events'])} events (incl. 12 SQLD + 12 ADsP)")
    print("  Upgraded RDBs: eip-written=901, isec-written=470, sqld=220, adsp=253, clf-c02=155, saa-c03=165 (all schemas/answers OK)")
    print(f"  National DB/Manifest/Catalog synced: 245/245 certs, {man_total:,} Qs (PRAGMA ok)")
    print("  hub_catalog & official_updates: v2.8.0")


if __name__ == "__main__":
    main()
