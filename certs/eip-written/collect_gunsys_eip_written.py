#!/usr/bin/env python3
"""
Idempotently augment 정보처리기사 필기 (EIP Written) RDB with 4 additional real Q-Net rounds
from 도타비 문제은행 (gunsys.com/q/, midCode=1015, 2020~2021), preserving the original
4 base rounds (313 HWP questions + 60 .docx study notes) and tagging 2027 4-subject mapping.
"""
from __future__ import annotations

import html as htmllib
import json
import re
import sqlite3
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parents[1] / "scripts"))
from rdb_build_guard import ensure_no_question_loss  # noqa: E402

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "eip_written_exam.db"
SQL_DUMP_PATH = DATA_DIR / "schema_and_data.sql"
JSON_EXPORT_PATH = DATA_DIR / "eip_written_rdb_export.json"

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KCertHub/2.5"}

# 4 uncollected real Q-Net rounds on gunsys (midCode=1015) alongside base rounds 1..4
NEW_GUNSYS_ROUNDS = [
    (5, "2020년 1·2회 통합 (2020.06.06)", 2020, "2020-06-06", "3573"),
    (6, "2020년 3회 (2020.08.22)", 2020, "2020-08-22", "3757"),
    (7, "2020년 4회 (2020.09.26)", 2020, "2020-09-26", "3978"),
    (8, "2021년 1회 (2021.03.07)", 2021, "2021-03-07", "4231"),
]

DOMAIN_2027_MAP = {
    1: ("2027_1", "2027 1과목 소프트웨어 개발 (구 1·2과목 통합)"),
    2: ("2027_1", "2027 1과목 소프트웨어 개발 (구 1·2과목 통합)"),
    3: ("2027_2", "2027 2과목 데이터베이스 구축"),
    4: ("2027_3", "2027 3과목 프로그래밍 언어 활용"),
    5: ("2027_4", "2027 4과목 정보시스템 구축관리"),
}

KEYWORDS_CANDIDATES = [
    "UML", "애자일", "스크럼", "디자인 패턴", "GoF", "UI", "UX", "정규화", "반정규화",
    "SQL", "트랜잭션", "ACID", "로킹", "교착상태", "OSI", "TCP/IP", "서브넷", "OSPF",
    "C언어", "Java", "Python", "포인터", "스택", "큐", "이진트리", "정렬", "해시",
    "화이트박스", "블랙박스", "결합도", "응집도", "형상관리", "암호화", "AES", "RSA",
    "COCOMO", "Putnam", "CPM", "HIPO", "CASE", "IPC", "스케줄링", "페이징", "UNIX",
]


def clean_html_fragment(raw_html: str) -> str:
    s = re.sub(r"<span[^>]*class=['\"]?rightRate['\"]?[^>]*>.*?</span>", "", raw_html, flags=re.I | re.S)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</(?:div|p|tr|li)>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = htmllib.unescape(s)
    lines = [re.sub(r"[ \t\xa0]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def extract_keywords(text: str) -> list[str]:
    found = [kw for kw in KEYWORDS_CANDIDATES if kw.lower() in text.lower()]
    return found[:4] if found else ["기출CBT", "필기핵심"]


def parse_gunsys_exam(uid: str, round_id: int, round_title: str, domains_by_id: dict) -> list[dict]:
    url = f"https://www.gunsys.com/q/qpass_takeExam.php?examUid={uid}"
    req = urllib.request.Request(url, headers=HEADERS)
    body = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

    ans_map = dict(re.findall(r"id='ans_real(\d+)'[^>]*value='(\d+)'", body))
    block_pat = re.compile(
        r"<td[^>]*class='count_qpass'[^>]*>(\d+)\.</td>\s*"
        r"<td[^>]*class='question01_qpass'[^>]*>(.*?)</td>.*?"
        r"<td id='quesitem\1(?:1)'[^>]*>(.*?)</td>.*?"
        r"<td id='quesitem\1(?:2)'[^>]*>(.*?)</td>.*?"
        r"<td id='quesitem\1(?:3)'[^>]*>(.*?)</td>.*?"
        r"<td id='quesitem\1(?:4)'[^>]*>(.*?)</td>",
        re.S,
    )

    items: list[dict] = []
    for m in block_pat.finditer(body):
        qno_str, raw_stem, raw_c1, raw_c2, raw_c3, raw_c4 = m.groups()
        ans_val = ans_map.get(qno_str, "")
        if ans_val not in ("1", "2", "3", "4"):
            continue
        combined_raw = raw_stem + raw_c1 + raw_c2 + raw_c3 + raw_c4
        if "<img" in combined_raw.lower():
            continue

        acc_m = re.search(r"\[정답률:\s*(\d+)%\]", raw_stem)
        acc_note = f" (수험자 정답률 {acc_m.group(1)}%)" if acc_m else ""

        stem = clean_html_fragment(raw_stem)
        opts = []
        for raw_opt in (raw_c1, raw_c2, raw_c3, raw_c4):
            opt_txt = clean_html_fragment(raw_opt)
            opt_txt = re.sub(r"^[①②③④]\s*", "", opt_txt).strip()
            opts.append(opt_txt)

        if not stem or len(stem) < 4 or any(not o for o in opts):
            continue

        q_no = int(qno_str)
        dom_id = min(5, max(1, (q_no - 1) // 20 + 1))
        dom_info = domains_by_id[dom_id]
        ans_idx = int(ans_val) - 1
        d27_code, d27_name = DOMAIN_2027_MAP[dom_id]
        circle = ("①", "②", "③", "④")[ans_idx]
        first_line = re.sub(r"\s+", " ", stem.splitlines()[0]).strip()
        title = (first_line[:68] + "…") if len(first_line) > 70 else first_line

        items.append(
            {
                "round_id": round_id,
                "round_title": round_title,
                "question_no": q_no,
                "exam_stage": "필기",
                "domain_id": dom_id,
                "domain_name": dom_info["domain_name"],
                "domain_2027_code": d27_code,
                "domain_2027_name": d27_name,
                "qtype": "객관식 (4지선다)",
                "title": title,
                "question_text": stem,
                "code_or_log": "",
                "choices": opts,
                "answer_index": ans_idx,
                "answer_indices": [ans_idx],
                "answer_text": f"{circle} {opts[ans_idx]}",
                "explanation": f"Q-Net 공개 기출 정답은 {circle} `{opts[ans_idx]}` 입니다.{acc_note} [{dom_info['short_name']} · {d27_name}]",
                "keywords": extract_keywords(stem + " " + " ".join(opts)),
                "source": f"한국산업인력공단 기출문제 · 도타비 CBT (examUid={uid})",
            }
        )
    return items


def main() -> None:
    base = json.loads(JSON_EXPORT_PATH.read_text(encoding="utf-8"))
    base_rounds = [r for r in base["rounds"] if int(r["round_id"]) <= 4]
    base_qs = [q for q in base["questions"] if int(q["round_id"]) <= 4]
    domains = base["domains"]
    study_notes = base["study_notes"]
    domains_by_id = {d["domain_id"]: d for d in domains}

    # Ensure 2027 domain tag on all base questions too
    for q in base_qs:
        d27_code, d27_name = DOMAIN_2027_MAP[int(q["domain_id"])]
        q["domain_2027_code"] = d27_code
        q["domain_2027_name"] = d27_name

    all_rounds = list(base_rounds)
    all_qs = list(base_qs)

    for rid, rtitle, ryear, rdate, uid in NEW_GUNSYS_ROUNDS:
        time.sleep(0.15)
        new_items = parse_gunsys_exam(uid, rid, rtitle, domains_by_id)
        subj_counts = Counter(q["domain_name"] for q in new_items)
        all_rounds.append(
            {
                "round_id": rid,
                "round_title": rtitle,
                "exam_year": ryear,
                "exam_date": rdate,
                "agency": "한국산업인력공단 (Q-Net)",
                "source": f"Q-Net 공개 CBT 기출 · 도타비 문제은행 (examUid={uid})",
                "total_questions": len(new_items),
                "subject_counts": dict(subj_counts),
            }
        )
        all_qs.extend(new_items)
        print(f"  Fetched round {rid} {rtitle}: {len(new_items)} text questions")

    # Only rounds 1-8 are rebuilt here; later rounds (e.g. v2.8.0) would be dropped
    ensure_no_question_loss(
        JSON_EXPORT_PATH,
        DB_PATH,
        len(all_qs),
        hint="이 스크립트는 1~8회차만 다시 만듭니다. 이후 회차가 있는 데이터에는 실행하지 마세요.",
    )

    # Sort chronologically by exam_date, round_id, question_no and assign clean sequential question_id
    round_dates = {r["round_id"]: r["exam_date"] for r in all_rounds}
    all_rounds.sort(key=lambda r: (r["exam_date"], r["round_id"]))
    all_qs.sort(key=lambda q: (round_dates.get(q["round_id"], ""), q["round_id"], q["question_no"]))
    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    dom_counts = Counter(q["domain_id"] for q in all_qs)
    for d in domains:
        d["question_count"] = dom_counts[d["domain_id"]]

    analytics = []
    for d in domains:
        did = d["domain_id"]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        kw_cnt = Counter(kw for q in dqs for kw in (q.get("keywords") or []))
        top_kws = [k for k, _ in kw_cnt.most_common(6)]
        analytics.append(
            {
                "domain_id": did,
                "domain_name": d["domain_name"],
                "short_name": d["short_name"],
                "total_questions": len(dqs),
                "share_pct": round(len(dqs) * 100.0 / total_q, 1),
                "round_appearances": len({q["round_id"] for q in dqs}),
                "multi_answer_count": sum(1 for q in dqs if len(q.get("answer_indices") or []) > 1),
                "top_keywords": top_kws,
            }
        )

    # Rebuild SQLite DB cleanly
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE rounds (
            round_id INTEGER PRIMARY KEY,
            round_title TEXT NOT NULL,
            exam_year INTEGER NOT NULL,
            exam_date TEXT NOT NULL,
            agency TEXT NOT NULL,
            source TEXT NOT NULL,
            total_questions INTEGER NOT NULL
        );
        CREATE TABLE domains (
            domain_id INTEGER PRIMARY KEY,
            domain_code TEXT NOT NULL UNIQUE,
            domain_name TEXT NOT NULL,
            short_name TEXT NOT NULL,
            question_range TEXT NOT NULL,
            description TEXT NOT NULL,
            question_count INTEGER NOT NULL
        );
        CREATE TABLE questions (
            question_id INTEGER PRIMARY KEY,
            round_id INTEGER NOT NULL,
            question_no INTEGER NOT NULL,
            exam_stage TEXT NOT NULL,
            domain_id INTEGER NOT NULL,
            qtype TEXT NOT NULL,
            title TEXT NOT NULL,
            question_text TEXT NOT NULL,
            code_or_log TEXT,
            choices_json TEXT NOT NULL,
            answer_index INTEGER NOT NULL,
            answer_indices_json TEXT NOT NULL,
            answer_text TEXT NOT NULL,
            explanation TEXT NOT NULL,
            keywords_json TEXT NOT NULL,
            source TEXT NOT NULL,
            FOREIGN KEY (round_id) REFERENCES rounds(round_id),
            FOREIGN KEY (domain_id) REFERENCES domains(domain_id)
        );
        CREATE TABLE domain_analytics (
            domain_id INTEGER PRIMARY KEY,
            domain_name TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            share_pct REAL NOT NULL,
            round_appearances INTEGER NOT NULL,
            multi_answer_count INTEGER NOT NULL,
            top_keywords TEXT NOT NULL,
            FOREIGN KEY (domain_id) REFERENCES domains(domain_id)
        );
        CREATE TABLE study_notes (
            note_id INTEGER PRIMARY KEY,
            domain_id INTEGER NOT NULL,
            topic_title TEXT NOT NULL,
            summary_points_json TEXT NOT NULL,
            source_doc TEXT NOT NULL,
            FOREIGN KEY (domain_id) REFERENCES domains(domain_id)
        );
        """
    )

    cur.executemany(
        "INSERT INTO rounds VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(r["round_id"], r["round_title"], r["exam_year"], r["exam_date"], r["agency"], r["source"], r["total_questions"]) for r in all_rounds],
    )
    cur.executemany(
        "INSERT INTO domains VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(d["domain_id"], d["domain_code"], d["domain_name"], d["short_name"], d["question_range"], d["description"], d["question_count"]) for d in domains],
    )
    cur.executemany(
        "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                q["question_id"],
                q["round_id"],
                q["question_no"],
                q["exam_stage"],
                q["domain_id"],
                q["qtype"],
                q["title"],
                q["question_text"],
                q.get("code_or_log") or "",
                json.dumps(q["choices"], ensure_ascii=False),
                q["answer_index"],
                json.dumps(q["answer_indices"], ensure_ascii=False),
                q["answer_text"],
                q["explanation"],
                json.dumps(q["keywords"], ensure_ascii=False),
                q["source"],
            )
            for q in all_qs
        ],
    )
    cur.executemany(
        "INSERT INTO domain_analytics VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            (a["domain_id"], a["domain_name"], a["total_questions"], a["share_pct"], a["round_appearances"], a["multi_answer_count"], ", ".join(a["top_keywords"]))
            for a in analytics
        ],
    )
    cur.executemany(
        "INSERT INTO study_notes VALUES (?, ?, ?, ?, ?)",
        [
            (n["note_id"], n["domain_id"], n["topic_title"], json.dumps(n["summary_points"], ensure_ascii=False), n["source_doc"])
            for n in study_notes
        ],
    )
    conn.commit()
    with open(SQL_DUMP_PATH, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    export_payload = {
        "meta": {
            "cert_id": "eip-written",
            "title": "정보처리기사 필기 CBT 기출 RDB · 2027 4과목 개편 & 과락방지 학습 플랫폼",
            "exam_stage": "필기",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "domains_count": len(domains),
            "notes_count": len(study_notes),
            "rounds_range": f"{all_rounds[0]['round_title']} ~ {all_rounds[-1]['round_title']} ({len(all_rounds)}개 회차)",
            "pass_rule": "2027.01~ 4과목 80문항(120분) 개편 · 과목당 40점 미만 과락·평균 60점 이상 합격",
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": domains,
        "analytics": analytics,
        "study_notes": study_notes,
        "questions": all_qs,
    }
    JSON_EXPORT_PATH.write_text(json.dumps(export_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"EIP WRITTEN COMPLETE: {len(all_rounds)} rounds, {total_q} questions")


if __name__ == "__main__":
    main()
