#!/usr/bin/env python3
"""
Merge the 4 existing flagship National Certifications (정보관리기술사, 정보처리기사,
정보보안기사, 빅데이터분석기사) into the unified National Certification master database
(data/national_exams.db) and manifest (data/national_banks/manifest.json) WITHOUT
duplicating entries inside search_index.json or overwriting dedicated flagship apps.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "national_exams.db"
MANIFEST_PATH = ROOT / "data" / "national_banks" / "manifest.json"
HUB_CATALOG_PATH = ROOT / "data" / "hub_catalog.json"

FLAGSHIP_IDS = ("itpe", "eip", "isec", "bda")


def _join_nonempty(*parts: object) -> str:
    cleaned = []
    for p in parts:
        if isinstance(p, list):
            s = "\n".join(str(x) for x in p if x)
        else:
            s = str(p or "")
        s = s.strip()
        if s:
            cleaned.append(s)
    return "\n\n".join(cleaned)


def load_eip_bundle() -> tuple[dict, list[dict]]:
    ew = json.loads((ROOT / "certs/eip-written/data/eip_written_rdb_export.json").read_text(encoding="utf-8"))
    ep = json.loads((ROOT / "certs/eip/data/eip_rdb_export.json").read_text(encoding="utf-8"))
    qs: list[dict] = []

    for q in ew.get("questions", []):
        choices = q.get("choices") or []
        ans_idx = q.get("answer_index")
        ans_num = (int(ans_idx) + 1) if isinstance(ans_idx, int) and 0 <= ans_idx < 4 else None
        qs.append(
            {
                "qid": f"eip-w-{q['question_id']}",
                "round_label": q.get("round_title") or "필기 CBT",
                "stage": "필기",
                "period": q.get("domain_name") or "CBT",
                "q_no": int(q.get("question_no") or 0),
                "question_type": "mcq4",
                "stem": _join_nonempty(q.get("title"), q.get("question_text"), q.get("code_or_log")),
                "options": [str(c) for c in choices],
                "answer": ans_num,
                "accuracy": None,
                "source": q.get("source") or "정보처리기사 필기 전용 RDB",
            }
        )

    for q in ep.get("questions", []):
        qs.append(
            {
                "qid": f"eip-p-{q['question_id']}",
                "round_label": q.get("round_title") or f"{q.get('year','')} {q.get('round_num','')}회".strip(),
                "stage": "실기",
                "period": q.get("major_name") or "필답형",
                "q_no": int(q.get("question_num") or 0),
                "question_type": "short_answer",
                "stem": _join_nonempty(q.get("question_header"), q.get("question_body"), q.get("code_snippet")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": "정보처리기사 실기 전용 RDB (2020~2026 전 회차)",
            }
        )

    for p in ep.get("predicted_questions", []):
        qs.append(
            {
                "qid": f"eip-pred-{p['pred_id']}",
                "round_label": "적중 예상",
                "stage": "실기",
                "period": p.get("major_name") or "예상",
                "q_no": int(p.get("pred_id") or 0),
                "question_type": "short_answer",
                "stem": _join_nonempty(p.get("question_header"), p.get("question_body"), p.get("code_snippet")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": "정보처리기사 실기 예상 20선",
            }
        )

    w_cnt = len(ew.get("questions", []))
    p_cnt = len(ep.get("questions", [])) + len(ep.get("predicted_questions", []))
    cert_info = {
        "id": "eip",
        "name": "정보처리기사",
        "grade_id": "eng",
        "grade_name": "기사",
        "field_code": "21",
        "field_name": "정보통신",
        "agency": "한국산업인력공단 (Q-Net)",
        "question_mode": "multi_stage",
        "question_count": len(qs),
        "rounds": [f"필기 CBT {len(ew.get('rounds', []))}회차 ({w_cnt})", f"실기 2020~2026 전 회차 ({len(ep.get('questions', []))}+{len(ep.get('predicted_questions', []))})"],
        "source_label": f"★ 심화 전용 RDB (필기 CBT {w_cnt} + 실기 {p_cnt})",
        "url": "./certs/eip/index.html",
        "is_flagship": True,
        "stages": [
            {"label": "필기", "url": "./certs/eip-written/index.html", "question_count": w_cnt, "rdb_status": "live"},
            {"label": "실기", "url": "./certs/eip/index.html", "question_count": p_cnt, "rdb_status": "live"},
        ],
    }
    return cert_info, qs


def load_itpe_bundle() -> tuple[dict, list[dict]]:
    it = json.loads((ROOT / "certs/itpe/data/itpe_rdb_export.json").read_text(encoding="utf-8"))
    hub = json.loads(HUB_CATALOG_PATH.read_text(encoding="utf-8"))
    it_hub = next((c for c in hub.get("certifications", []) if c.get("id") == "itpe"), {})
    mini_interview = it_hub.get("practical_questions", [])

    qs: list[dict] = []
    for q in it.get("questions", []):
        qs.append(
            {
                "qid": f"itpe-w-{q['question_id']}",
                "round_label": q.get("round_title") or f"제{q.get('round_id','')}회",
                "stage": "필기",
                "period": q.get("period_name") or "논술",
                "q_no": int(q.get("question_no") or 0),
                "question_type": "essay",
                "stem": _join_nonempty(q.get("question_header"), q.get("sub_prompts")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": q.get("source") or "정보관리기술사 전용 RDB (120~140회)",
            }
        )
    for p in it.get("predicted_topics", []):
        qs.append(
            {
                "qid": f"itpe-pred-{p['pred_id']}",
                "round_label": "예상 20선",
                "stage": "필기",
                "period": p.get("target_period") or "예상",
                "q_no": int(p.get("pred_id") or 0),
                "question_type": "essay",
                "stem": _join_nonempty(p.get("question_header"), p.get("basis")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": "정보관리기술사 예상 20선",
            }
        )
    for idx, qq in enumerate(mini_interview, start=1):
        qs.append(
            {
                "qid": f"itpe-int-{idx}",
                "round_label": "구술 면접",
                "stage": "면접",
                "period": "면접 미니팩",
                "q_no": idx,
                "question_type": "interview",
                "stem": _join_nonempty(qq.get("title"), qq.get("question")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": "정보관리기술사 구술 면접 미니팩",
            }
        )

    past_cnt = len(it.get("questions", []))
    pred_cnt = len(it.get("predicted_topics", []))
    written_cnt = past_cnt + pred_cnt
    cert_info = {
        "id": "itpe",
        "name": "정보관리기술사",
        "grade_id": "pe",
        "grade_name": "기술사",
        "field_code": "21",
        "field_name": "정보통신",
        "agency": "한국산업인력공단 (Q-Net)",
        "question_mode": "multi_stage",
        "question_count": len(qs),
        "rounds": [f"제120~140회 전 교시 ({past_cnt}+{pred_cnt})", f"구술 면접 ({len(mini_interview)})"],
        "source_label": f"★ 심화 전용 RDB (논술 {written_cnt} + 면접 {len(mini_interview)})",
        "url": "./certs/itpe/index.html",
        "is_flagship": True,
        "stages": [
            {"label": "필기", "url": "./certs/itpe/index.html", "question_count": written_cnt, "rdb_status": "live"},
            {"label": "면접", "url": "./index.html#mini-itpe", "question_count": len(mini_interview), "rdb_status": "mini"},
        ],
    }
    return cert_info, qs


def load_isec_bundle() -> tuple[dict, list[dict]]:
    iw = json.loads((ROOT / "certs/isec-written/data/isec_written_rdb_export.json").read_text(encoding="utf-8"))
    ip = json.loads((ROOT / "certs/isec/data/isec_rdb_export.json").read_text(encoding="utf-8"))
    qs: list[dict] = []

    for q in iw.get("questions", []):
        choices = q.get("choices") or []
        ans_idx = q.get("answer_index")
        ans_num = (int(ans_idx) + 1) if isinstance(ans_idx, int) and 0 <= ans_idx < 4 else None
        qs.append(
            {
                "qid": f"isec-w-{q['question_id']}",
                "round_label": q.get("round_title") or "필기 5과목 CBT",
                "stage": "필기",
                "period": q.get("domain_name") or "CBT",
                "q_no": int(q.get("question_no") or 0),
                "question_type": "mcq4",
                "stem": _join_nonempty(q.get("title"), q.get("question_text"), q.get("code_or_log")),
                "options": [str(c) for c in choices],
                "answer": ans_num,
                "accuracy": None,
                "source": q.get("source") or "정보보안기사 필기 전용 RDB",
            }
        )
    for q in ip.get("questions", []):
        qs.append(
            {
                "qid": f"isec-p-{q['question_id']}",
                "round_label": q.get("round_title") or f"제{q.get('round_id','')}회",
                "stage": "실기",
                "period": q.get("domain_name") or "실무형",
                "q_no": int(q.get("question_no") or 0),
                "question_type": "short_answer",
                "stem": _join_nonempty(q.get("title"), q.get("question_text"), q.get("code_or_log")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": q.get("source") or "정보보안기사 실기 전용 RDB (제10~26회)",
            }
        )
    for p in ip.get("predicted", []):
        qs.append(
            {
                "qid": f"isec-pred-{p['pred_id']}",
                "round_label": "예상 15선",
                "stage": "실기",
                "period": p.get("domain_name") or "예상",
                "q_no": int(p.get("pred_id") or 0),
                "question_type": "short_answer",
                "stem": _join_nonempty(p.get("title"), p.get("question_text"), p.get("code_or_log")),
                "options": [],
                "answer": None,
                "accuracy": None,
                "source": "정보보안기사 실기 예상 15선",
            }
        )

    iw_cnt = len(iw.get("questions", []))
    ip_past = len(ip.get("questions", []))
    ip_pred = len(ip.get("predicted", []))
    ip_cnt = ip_past + ip_pred
    cert_info = {
        "id": "isec",
        "name": "정보보안기사",
        "grade_id": "eng",
        "grade_name": "기사",
        "field_code": "21",
        "field_name": "정보통신",
        "agency": "한국방송통신전파진흥원 (KCA 위탁)",
        "question_mode": "multi_stage",
        "question_count": len(qs),
        "rounds": [f"필기 5과목 ({iw_cnt})", f"실기 제10~26회 ({ip_past}+{ip_pred})"],
        "source_label": f"★ 심화 전용 RDB (필기 {iw_cnt} + 실기 {ip_cnt})",
        "url": "./certs/isec/index.html",
        "is_flagship": True,
        "stages": [
            {"label": "필기", "url": "./certs/isec-written/index.html", "question_count": iw_cnt, "rdb_status": "live"},
            {"label": "실기", "url": "./certs/isec/index.html", "question_count": ip_cnt, "rdb_status": "live"},
        ],
    }
    return cert_info, qs


def load_bda_bundle() -> tuple[dict, list[dict]]:
    bd = json.loads((ROOT / "certs/bda/data/bda_rdb_export.json").read_text(encoding="utf-8"))
    qs: list[dict] = []
    written_cnt = 0
    practical_cnt = 0

    for q in bd.get("questions", []):
        st = q.get("exam_stage") or "필기"
        if st == "필기":
            written_cnt += 1
        else:
            practical_cnt += 1
        opts = q.get("options") or []
        corr = q.get("correct_choice")
        ans_num = int(corr) if isinstance(corr, int) and 1 <= corr <= 4 else None
        qs.append(
            {
                "qid": f"bda-{q['question_id']}",
                "round_label": q.get("round_title") or f"제{q.get('round_id','')}회",
                "stage": st,
                "period": q.get("domain_name") or st,
                "q_no": int(q.get("question_no") or 0),
                "question_type": "mcq4" if opts else "coding",
                "stem": _join_nonempty(q.get("title"), q.get("question_text"), q.get("code_or_log")),
                "options": [str(o) for o in opts],
                "answer": ans_num,
                "accuracy": None,
                "source": q.get("source") or "빅데이터분석기사 통합 RDB",
            }
        )

    cert_info = {
        "id": "bda",
        "name": "빅데이터분석기사",
        "grade_id": "eng",
        "grade_name": "기사",
        "field_code": "21",
        "field_name": "정보통신",
        "agency": "한국데이터산업진흥원 (K-Data 위탁)",
        "question_mode": "multi_stage",
        "question_count": len(qs),
        "rounds": [f"필기 4과목 ({written_cnt})", f"실기 작업형 1~3유형 ({practical_cnt})"],
        "source_label": f"★ 심화 전용 RDB (필기 {written_cnt} + 실기 {practical_cnt})",
        "url": "./certs/bda/index.html",
        "is_flagship": True,
        "stages": [
            {"label": "필기", "url": "./certs/bda/index.html", "question_count": written_cnt, "rdb_status": "live"},
            {"label": "실기", "url": "./certs/bda/index.html#practical", "question_count": practical_cnt, "rdb_status": "live"},
        ],
    }
    return cert_info, qs


def main() -> None:
    if not DB_PATH.exists() or not MANIFEST_PATH.exists():
        raise FileNotFoundError("Run scripts/collect_national_exams.py first to initialize DB and manifest.")

    bundles = [
        load_itpe_bundle(),
        load_eip_bundle(),
        load_isec_bundle(),
        load_bda_bundle(),
    ]

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM questions WHERE cert_id IN (?, ?, ?, ?)", FLAGSHIP_IDS)
    cur.execute("DELETE FROM certifications WHERE cert_id IN (?, ?, ?, ?)", FLAGSHIP_IDS)

    for cinfo, qs in bundles:
        cur.execute(
            "INSERT INTO certifications VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                cinfo["id"],
                cinfo["grade_id"],
                cinfo["grade_name"],
                cinfo["field_code"],
                cinfo["field_name"],
                cinfo["name"],
                cinfo["agency"],
                cinfo["question_mode"],
                cinfo["source_label"],
                len(qs),
            ),
        )
        cur.executemany(
            "INSERT INTO questions (qid, cert_id, round_label, stage, period, q_no, question_type, stem, options_json, answer, accuracy, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    q["qid"],
                    cinfo["id"],
                    q["round_label"],
                    q["stage"],
                    q["period"],
                    q["q_no"],
                    q["question_type"],
                    q["stem"],
                    json.dumps(q["options"], ensure_ascii=False),
                    q["answer"],
                    q["accuracy"],
                    q["source"],
                )
                for q in qs
            ],
        )

    conn.commit()
    chk = cur.execute("PRAGMA integrity_check").fetchone()[0]
    db_certs = cur.execute("SELECT COUNT(*) FROM certifications").fetchone()[0]
    db_qs = cur.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    conn.close()
    assert chk == "ok", f"DB integrity check failed: {chk}"

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    certs_map = manifest.get("certs", {})
    for cinfo, _ in bundles:
        certs_map[cinfo["id"]] = cinfo

    grade_counts: dict[str, int] = {}
    grade_q_counts: dict[str, int] = {}
    for cinfo in certs_map.values():
        gid = cinfo["grade_id"]
        grade_counts[gid] = grade_counts.get(gid, 0) + 1
        grade_q_counts[gid] = grade_q_counts.get(gid, 0) + int(cinfo["question_count"])

    by_bank_type: dict[str, int] = {}
    for cinfo in certs_map.values():
        if cinfo.get("is_flagship"):
            cinfo.setdefault("bank_type", "past_exam")
        bt = cinfo.get("bank_type", "past_exam")
        by_bank_type[bt] = by_bank_type.get(bt, 0) + 1

    manifest["meta"]["version"] = "2.7.0"
    manifest["meta"]["total_certs"] = len(certs_map)
    manifest["meta"]["total_questions"] = sum(int(c["question_count"]) for c in certs_map.values())
    manifest["meta"]["by_grade_certs"] = grade_counts
    manifest["meta"]["by_grade_questions"] = grade_q_counts
    manifest["meta"]["by_bank_type"] = by_bank_type
    manifest["certs"] = certs_map
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"MERGED FLAGSHIPS: {db_certs} national certs / {db_qs} total questions in DB & manifest\n"
        f"  by_grade_certs: {grade_counts}\n"
        f"  by_grade_questions: {grade_q_counts}"
    )


if __name__ == "__main__":
    main()
