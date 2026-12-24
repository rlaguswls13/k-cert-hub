#!/usr/bin/env python3
"""
Idempotently collect real 2026 IT CBT restored past exams from moducbt.com (robots.txt Allow: /)
and append them to K-Cert Hub's 4 flagship written/MCQ RDB exports:
  1. certs/eip-written/data/eip_written_rdb_export.json (round_id 9, 10, 11)
  2. certs/isec-written/data/isec_written_rdb_export.json (round_id 7, 8, 9)
  3. certs/sqld/data/sqld_rdb_export.json (round_id 7, 8)
  4. certs/adsp/data/adsp_rdb_export.json (round_id 50, 51 — 1-indexed correct_choice!)

Strictly sequential (0.85s delay) with HTTP 429 Retry-After / exponential backoff.
Strictly text-only MCQs (excludes question_img, <img>, <svg>, cloudfront.net, or option images).
"""
from __future__ import annotations

import html as htmllib
import json
import re
import ssl
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIRCLED = ["①", "②", "③", "④"]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36 KCertHub/2.8"
}
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE


def fetch_raw(url: str, timeout: int = 18, retries: int = 3) -> bytes:
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            if attempt >= retries:
                raise
            if err.code == 429:
                ra = err.headers.get("Retry-After") if err.headers else None
                try:
                    wait_s = max(12.0, float(ra)) if ra else float(15 * (attempt + 1))
                except ValueError:
                    wait_s = float(15 * (attempt + 1))
                print(f"  [429] Sleeping {wait_s:.0f}s before retry ({attempt + 1}/{retries})...")
                time.sleep(wait_s)
            else:
                time.sleep(1.0 * (attempt + 1))
        except Exception:
            if attempt >= retries:
                raise
            time.sleep(1.0 * (attempt + 1))
    return b""


def clean_html_text(raw_html: str) -> str:
    if not raw_html:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", raw_html, flags=re.I)
    s = re.sub(r"</(?:div|p|li|tr|h\d)>", "\n", s, flags=re.I)
    s = re.sub(r"<li[^>]*>", "• ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = htmllib.unescape(s)
    lines = [re.sub(r"[ \t\xa0]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def contains_visual_tag(raw_str: str) -> bool:
    low = (raw_str or "").lower()
    return "<img" in low or "<svg" in low or "cloudfront.net" in low


def fetch_moducbt_exam(exam_id: int) -> list[dict]:
    time.sleep(0.85)
    url = f"https://moducbt.com/exam/solution/{exam_id}"
    raw = fetch_raw(url).decode("utf-8", errors="ignore")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', raw)
    if not m:
        raise RuntimeError(f"No __NEXT_DATA__ found for exam={exam_id}")
    nd = json.loads(m.group(1))
    raw_qs = nd["props"]["pageProps"]["initialState"]["mockExam"]["questions"]

    out: list[dict] = []
    seen_qnos: set[int] = set()
    for idx, q in enumerate(raw_qs, start=1):
        if q.get("question_img"):
            continue
        raw_stem = q.get("question") or ""
        if contains_visual_tag(raw_stem):
            continue
        obj = q.get("objectiveData")
        if not isinstance(obj, dict):
            continue
        ans = obj.get("answer")
        if ans not in (1, 2, 3, 4):
            continue
        raw_opts = obj.get("content") or []
        if len(raw_opts) != 4:
            continue
        if any(contains_visual_tag(o.get("content") or "") or (o.get("url") or "").strip() for o in raw_opts):
            continue

        stem = clean_html_text(raw_stem)
        opts = [re.sub(r"^[①②③④]\s*", "", clean_html_text(o.get("content") or "")).strip() for o in raw_opts]
        if not stem or len(stem) < 4 or any(not o for o in opts):
            continue

        raw_sol = q.get("solution") or ""
        expl = ""
        if raw_sol and not contains_visual_tag(raw_sol) and not q.get("solution_img"):
            expl = clean_html_text(raw_sol)[:700].strip()

        qno = int(q.get("number") or idx)
        while qno in seen_qnos:
            qno += 100
        seen_qnos.add(qno)

        first_line = stem.splitlines()[0].strip()
        title = first_line[:68] + ("…" if len(first_line) > 68 else "")
        out.append(
            {
                "qno": qno,
                "title": title,
                "stem": stem,
                "choices": opts,
                "ans_1idx": int(ans),
                "ans_0idx": int(ans) - 1,
                "expl": expl or "모두CBT 기출복원 해설 참고.",
            }
        )
    return out


def extract_keywords(stem: str, fallback: str) -> list[str]:
    found = re.findall(r"\b[A-Za-z][A-Za-z0-9_/-]{2,20}\b", stem)
    stop = {"the", "and", "for", "with", "that", "from", "into", "select", "where", "null", "true", "false", "not", "all", "are", "was", "has", "can", "will", "this", "each"}
    uniq: list[str] = []
    for tok in found:
        if tok.lower() in stop:
            continue
        if tok not in uniq:
            uniq.append(tok)
        if len(uniq) >= 5:
            break
    return uniq or [fallback]


def refresh_eip_written() -> tuple[int, int]:
    path = ROOT / "certs/eip-written/data/eip_written_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) <= 8]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) <= 8]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1

    specs = [
        (9, 116229, "2026년 1회 기출복원 (4과목 80문항)", "2026-03-01"),
        (10, 116228, "2026년 2회 기출복원 (4과목 80문항)", "2026-05-15"),
        (11, 116694, "2026년 3회 기출복원 (4과목 80문항)", "2026-08-20"),
    ]
    new_rounds = []
    new_qs = []
    for rid, ex_id, rtitle, rdate in specs:
        print(f"[eip-written] Fetching exam={ex_id} ({rtitle})...")
        items = fetch_moducbt_exam(ex_id)
        subj_counts: Counter[str] = Counter()
        for it in items:
            qno = it["qno"]
            if qno <= 20:
                did, dname, c27, n27 = 2, "2과목 소프트웨어 개발", "2027_1", "2027 1과목 소프트웨어 개발"
            elif qno <= 40:
                did, dname, c27, n27 = 3, "3과목 데이터베이스 구축", "2027_2", "2027 2과목 데이터베이스 구축"
            elif qno <= 60:
                did, dname, c27, n27 = 4, "4과목 프로그래밍 언어 활용", "2027_3", "2027 3과목 프로그래밍 언어 활용"
            else:
                did, dname, c27, n27 = 5, "5과목 정보시스템 구축관리", "2027_4", "2027 4과목 정보시스템 구축관리"
            subj_counts[str(did)] += 1
            a0 = it["ans_0idx"]
            new_qs.append(
                {
                    "question_id": next_qid,
                    "round_id": rid,
                    "round_title": rtitle,
                    "question_no": qno,
                    "exam_stage": "필기",
                    "domain_id": did,
                    "domain_name": dname,
                    "qtype": "객관식 4지선다",
                    "title": it["title"],
                    "question_text": it["stem"],
                    "code_or_log": "",
                    "choices": it["choices"],
                    "answer_index": a0,
                    "answer_indices": [a0],
                    "answer_text": f"{CIRCLED[a0]} {it['choices'][a0]}",
                    "explanation": it["expl"],
                    "keywords": extract_keywords(it["stem"], "2026기출복원"),
                    "source": f"모두CBT 기출복원 (exam={ex_id})",
                    "domain_2027_code": c27,
                    "domain_2027_name": n27,
                }
            )
            next_qid += 1
        new_rounds.append(
            {
                "round_id": rid,
                "round_title": rtitle,
                "exam_year": 2026,
                "exam_date": rdate,
                "agency": "한국산업인력공단 (Q-Net) · 복원",
                "source": f"모두CBT 기출복원 (exam={ex_id})",
                "total_questions": len(items),
                "subject_counts": dict(sorted(subj_counts.items())),
            }
        )
        print(f"  -> added {len(items)} clean text-only MCQs")

    all_rounds = base_rounds + new_rounds
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_rounds: dict[int, set[int]] = {}
    dom_multi: Counter[int] = Counter()
    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        dom_rounds.setdefault(did, set()).add(int(q["round_id"]))
        if len(q.get("answer_indices") or []) > 1:
            dom_multi[did] += 1

    old_an = {int(a["domain_id"]): a for a in d["analytics"]}
    new_an = []
    for dom in d["domains"]:
        did = int(dom["domain_id"])
        prev = old_an.get(did, {})
        new_an.append(
            {
                "domain_id": did,
                "domain_name": dom["domain_name"],
                "short_name": prev.get("short_name", dom["domain_name"].split(" ", 1)[-1]),
                "total_questions": by_dom[did],
                "share_pct": round(by_dom[did] * 100.0 / total, 1),
                "round_appearances": len(dom_rounds.get(did, set())),
                "multi_answer_count": dom_multi[did],
                "top_keywords": prev.get("top_keywords", []),
            }
        )

    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = new_an
    d["meta"]["rounds_count"] = len(all_rounds)
    d["meta"]["questions_count"] = total
    d["meta"]["rounds_range"] = f"2020년 1·2회 통합 ~ 2026년 3회 기출복원 ({len(all_rounds)}개 회차)"
    d["meta"]["updated_at"] = "2026-12-25"
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def refresh_isec_written() -> tuple[int, int]:
    path = ROOT / "certs/isec-written/data/isec_written_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) <= 6]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) <= 6]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1
    dom_map = {int(x["domain_id"]): x["domain_name"] for x in d["domains"]}

    specs = [
        (7, 116260, "2026년 1회 필기 기출복원", "2026-03-15"),
        (8, 116259, "2026년 2회 필기 기출복원", "2026-06-15"),
        (9, 116258, "2026년 4회 필기 기출복원", "2026-10-15"),
    ]
    new_rounds = []
    new_qs = []
    for rid, ex_id, rtitle, rdate in specs:
        print(f"[isec-written] Fetching exam={ex_id} ({rtitle})...")
        items = fetch_moducbt_exam(ex_id)
        for it in items:
            qno = it["qno"]
            did = min(5, max(1, ((qno - 1) // 20) + 1))
            a0 = it["ans_0idx"]
            kws = ", ".join(extract_keywords(it["stem"], "정보보안2026"))
            new_qs.append(
                {
                    "question_id": next_qid,
                    "round_id": rid,
                    "round_title": rtitle,
                    "exam_year": 2026,
                    "agency": "KCA (복원)",
                    "question_no": qno,
                    "domain_id": did,
                    "domain_name": dom_map[did],
                    "title": it["title"],
                    "question_text": it["stem"],
                    "code_or_log": "",
                    "choices": it["choices"],
                    "answer_index": a0,
                    "answer_indices": [a0],
                    "answer_text": f"{a0 + 1}번: {it['choices'][a0]}",
                    "explanation": it["expl"],
                    "keywords": kws,
                    "source": f"모두CBT 기출복원 (exam={ex_id})",
                }
            )
            next_qid += 1
        new_rounds.append(
            {
                "round_id": rid,
                "round_title": rtitle,
                "exam_year": 2026,
                "exam_date": rdate,
                "agency": "KCA (복원)",
                "key_trend": f"2026년 실제 시행 필기 기출복원 ({len(items)}문항, 텍스트 전용)",
            }
        )
        print(f"  -> added {len(items)} clean text-only MCQs")

    all_rounds = base_rounds + new_rounds
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_rounds: dict[int, set[int]] = {}
    restored: Counter[int] = Counter()
    curated: Counter[int] = Counter()
    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        dom_rounds.setdefault(did, set()).add(int(q["round_id"]))
        if "복원" in str(q.get("source", "")) or "복원" in str(q.get("round_title", "")):
            restored[did] += 1
        else:
            curated[did] += 1

    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = [
        {
            "domain_id": int(dom["domain_id"]),
            "domain_name": dom["domain_name"],
            "total_questions": by_dom[int(dom["domain_id"])],
            "share_pct": round(by_dom[int(dom["domain_id"])] * 100.0 / total, 1),
            "round_appearances": len(dom_rounds.get(int(dom["domain_id"]), set())),
            "restored_count": restored[int(dom["domain_id"])],
            "curated_count": curated[int(dom["domain_id"])],
            "pass_rule": "20문항 배정 · 최소 8문항(40점) 이상 필수 (과락 방지)",
        }
        for dom in d["domains"]
    ]
    d["meta"]["rounds_count"] = len(all_rounds)
    d["meta"]["questions_count"] = total
    d["meta"]["rounds_range"] = f"기출복원 6트랙(2022~2026) + 모의 2회 + 2027 신설영역 20선 · 총 {total}문항"
    d["meta"]["updated_at"] = "2026-12-25"
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def classify_sqld(qno: int, stem: str) -> tuple[int, int]:
    if qno <= 10:
        if re.search(r"정규화|반정규화|성능|파티셔닝|인덱스|분산", stem):
            return 1, 2
        return 1, 1
    up = stem.upper()
    if re.search(r"PIVOT|UNPIVOT|REGEXP|\bTOP\b|\bFETCH\b|ROWNUM|OFFSET", up):
        return 2, 6
    if re.search(r"\bOVER\s*\(|\bRANK\b|ROW_NUMBER|\bLAG\b|\bLEAD\b|ROLLUP|CUBE|GROUPING|START WITH|CONNECT BY", up):
        return 2, 5
    if re.search(r"\bJOIN\b|서브쿼리|UNION|INTERSECT|MINUS|EXCEPT|EXISTS", up):
        return 2, 4
    return 2, 3


def refresh_sqld() -> tuple[int, int]:
    path = ROOT / "certs/sqld/data/sqld_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) <= 6]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) <= 6]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1
    subj_map = {int(s["subject_id"]): s["subject_name"] for s in d["subjects"]}
    dom_map = {int(x["domain_id"]): x["domain_name"] for x in d["domains"]}

    specs = [
        (7, 111926, "2026 기출유형 50객관식 실전 1회", "2026-09-01"),
        (8, 111927, "2026 기출유형 50객관식 실전 2회", "2026-11-01"),
    ]
    new_rounds = []
    new_qs = []
    for rid, ex_id, rtitle, rdate in specs:
        print(f"[sqld] Fetching exam={ex_id} ({rtitle})...")
        items = fetch_moducbt_exam(ex_id)
        for it in items:
            qno = it["qno"]
            sid, did = classify_sqld(qno, it["stem"])
            a0 = it["ans_0idx"]
            new_qs.append(
                {
                    "question_id": next_qid,
                    "round_id": rid,
                    "round_title": rtitle,
                    "exam_year": 2026,
                    "agency": "K-Data (기출유형 모의)",
                    "question_no": qno,
                    "subject_id": sid,
                    "subject_name": subj_map[sid],
                    "domain_id": did,
                    "domain_name": dom_map[did],
                    "qtype_id": 1,
                    "qtype_name": "객관식 4지선다",
                    "title": it["title"],
                    "question_text": it["stem"],
                    "code_or_log": "",
                    "choices": it["choices"],
                    "answer_index": a0,
                    "answer_text": f"{CIRCLED[a0]} {it['choices'][a0]}",
                    "acceptable_answers": "",
                    "core_keywords": ", ".join(extract_keywords(it["stem"], "SQLD")),
                    "explanation": it["expl"],
                    "source": f"모두CBT SQLD 기출유형 (exam={ex_id})",
                    "study_tip": "",
                }
            )
            next_qid += 1
        new_rounds.append(
            {
                "round_id": rid,
                "round_title": rtitle,
                "exam_year": 2026,
                "exam_date": rdate,
                "agency": "K-Data (기출유형 모의)",
                "key_trend": f"SQLD 50문항 100% 객관식 체제 실전 모의 ({len(items)}문항, 텍스트 전용)",
            }
        )
        print(f"  -> added {len(items)} clean text-only MCQs")

    all_rounds = base_rounds + new_rounds
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_mcq: Counter[int] = Counter()
    dom_short: Counter[int] = Counter()
    dom_rounds: dict[int, set[int]] = {}
    mcq_total = short_total = s1_total = s2_total = 0
    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        dom_rounds.setdefault(did, set()).add(int(q["round_id"]))
        if int(q.get("qtype_id", 1)) == 1:
            dom_mcq[did] += 1
            mcq_total += 1
        else:
            dom_short[did] += 1
            short_total += 1
        if int(q.get("subject_id", 2)) == 1:
            s1_total += 1
        else:
            s2_total += 1

    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = [
        {
            "domain_id": int(dom["domain_id"]),
            "subject_id": int(dom["subject_id"]),
            "subject_name": subj_map[int(dom["subject_id"])],
            "domain_name": dom["domain_name"],
            "total_questions": by_dom[int(dom["domain_id"])],
            "share_pct": round(by_dom[int(dom["domain_id"])] * 100.0 / total, 1),
            "mcq_count": dom_mcq[int(dom["domain_id"])],
            "short_count": dom_short[int(dom["domain_id"])],
            "round_appearances": len(dom_rounds.get(int(dom["domain_id"]), set())),
        }
        for dom in d["domains"]
    ]
    d["meta"].update(
        {
            "rounds_count": len(all_rounds),
            "questions_count": total,
            "mcq_count": mcq_total,
            "short_count": short_total,
            "subject1_count": s1_total,
            "subject2_count": s2_total,
            "updated_at": "2026-12-25",
        }
    )
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def refresh_adsp() -> tuple[int, int]:
    path = ROOT / "certs/adsp/data/adsp_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) not in (50, 51)]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) not in (50, 51)]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1
    dom_map = {int(x["domain_id"]): x["domain_name"] for x in d["domains"]}

    specs = [
        (50, 33748, "2026 기출유형 50객관식 실전 1회", "2026-09-01"),
        (51, 33749, "2026 기출유형 50객관식 실전 2회", "2026-11-01"),
    ]
    new_rounds = []
    new_qs = []
    for rid, ex_id, rtitle, rdate in specs:
        print(f"[adsp] Fetching exam={ex_id} ({rtitle})...")
        items = fetch_moducbt_exam(ex_id)
        for it in items:
            qno = it["qno"]
            did = 1 if qno <= 10 else (2 if qno <= 20 else 3)
            a1 = it["ans_1idx"]  # ADsP schema is 1-indexed correct_choice!
            a0 = it["ans_0idx"]
            new_qs.append(
                {
                    "question_id": next_qid,
                    "round_id": rid,
                    "round_title": rtitle,
                    "exam_year": 2026,
                    "agency": "Kdata (기출유형 모의)",
                    "question_no": qno,
                    "domain_id": did,
                    "domain_name": dom_map[did],
                    "qtype_id": 1,
                    "qtype_name": "객관식 (4지선다)",
                    "default_score": 2,
                    "subtopic": "데이터 이해" if did == 1 else ("분석 기획" if did == 2 else "데이터 분석·통계"),
                    "title": it["title"],
                    "question_text": it["stem"],
                    "code_or_log": "",
                    "choices": it["choices"],
                    "correct_choice": a1,
                    "answer_text": f"{CIRCLED[a0]} {it['choices'][a0]}",
                    "core_keywords": ", ".join(extract_keywords(it["stem"], "ADsP")),
                    "explanation": it["expl"],
                    "source": f"모두CBT ADsP 기출유형 (exam={ex_id})",
                }
            )
            next_qid += 1
        new_rounds.append(
            {
                "round_id": rid,
                "round_title": rtitle,
                "exam_year": 2026,
                "exam_date": rdate,
                "agency": "Kdata (기출유형 모의)",
                "key_trend": f"ADsP 50문항 100% 객관식 체제 실전 모의 ({len(items)}문항, 텍스트 전용)",
            }
        )
        print(f"  -> added {len(items)} clean text-only MCQs")

    all_rounds = base_rounds + new_rounds
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_mcq: Counter[int] = Counter()
    dom_short: Counter[int] = Counter()
    dom_rounds: dict[int, set[int]] = {}
    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        dom_rounds.setdefault(did, set()).add(int(q["round_id"]))
        if int(q.get("qtype_id", 1)) == 1:
            dom_mcq[did] += 1
        else:
            dom_short[did] += 1

    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = [
        {
            "domain_id": int(dom["domain_id"]),
            "domain_name": dom["domain_name"],
            "total_questions": by_dom[int(dom["domain_id"])],
            "share_pct": round(by_dom[int(dom["domain_id"])] * 100.0 / total, 1),
            "mcq_count": dom_mcq[int(dom["domain_id"])],
            "short_count": dom_short[int(dom["domain_id"])],
            "round_appearances": len(dom_rounds.get(int(dom["domain_id"]), set())),
            "primary_qtype": f"객관식 {dom_mcq[int(dom['domain_id'])]} / 단답(암기보조) {dom_short[int(dom['domain_id'])]}",
        }
        for dom in d["domains"]
    ]
    d["meta"].update(
        {
            "rounds_count": len(all_rounds),
            "questions_count": total,
            "rounds_range": f"제15~36회 복원 + 출제기준 핵심 + 제40~48회 핵심 20선 + 2026 실전 2회 ({total}문항)",
            "updated_at": "2026-12-25",
        }
    )
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def main() -> None:
    results = {}
    for name, fn in [
        ("eip-written", refresh_eip_written),
        ("isec-written", refresh_isec_written),
        ("sqld", refresh_sqld),
        ("adsp", refresh_adsp),
    ]:
        before, after = fn()
        results[name] = (before, after, after - before)
    print("\n=== SUMMARY (refresh_it_exams_2026.py) ===")
    for name, (b, a, delta) in results.items():
        print(f"  {name:14}: {b} -> {a} (+{delta})")


if __name__ == "__main__":
    main()
