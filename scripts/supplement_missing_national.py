#!/usr/bin/env python3
"""
Supplement missing National Technical Certification past exam banks (catalog-only -> Live)
using robots.txt Allow:/ public sources:
  1. Q-Net 기술사 기출문제 게시판 (code=1203) alias matching (e.g. 기계기술사 -> 기계제작기술사)
  2. 모두CBT (https://moducbt.com/, robots.txt Allow: /) - OBJECTIVE text-only CBT + 해설
  3. 전자문제집 CBT (https://www.comcbt.com/, robots.txt Allow: /) - 교사용 PDF 기출

Preserves all existing Live banks in data/national_banks/ and flagship RDBs,
rebuilds manifest.json, compact v2 search_index.json, data/national_exams.db,
and data/national_certs.json.
"""
from __future__ import annotations

import concurrent.futures
import html as htmllib
import io
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from pypdf import PdfReader

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_national_catalog
import collect_national_exams
import merge_flagships_into_national

ROOT = SCRIPTS_DIR.parent
CATALOG_PATH = ROOT / "data" / "national_certs.json"
BANKS_DIR = ROOT / "data" / "national_banks"
MANIFEST_PATH = BANKS_DIR / "manifest.json"
SEARCH_INDEX_PATH = BANKS_DIR / "search_index.json"
DB_PATH = ROOT / "data" / "national_exams.db"

FLAGSHIP_IDS = {"itpe", "eip", "isec", "bda"}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0 Safari/537.36 KCertHub/2.6"
}

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

# Explicit official/renamed slug overrides on moducbt.com
MODUCBT_SLUG_OVERRIDES: dict[str, str] = {
    "met-eng": "기상기사-필기-기출-과년도-암기장",          # 기상기후기사 (구 기상기사)
    "food-eng": "식품안전기사-필기-기출-과년도-암기장",     # 식품기사 (식품안전기사 연계)
    "print-eng": "인쇄설계기사-필기-기출-과년도-암기장",    # 인쇄기사 (인쇄설계기사 연계)
    "print-ind": "디지털인쇄산업기사-필기-기출-과년도-암기장",  # 인쇄산업기사 (디지털인쇄산업기사 연계)
}

# Explicit board paths on comcbt.com for certs unavailable in moducbt OBJECTIVE
COMCBT_BOARD_MAP: dict[str, str] = {
    "aero-eng": "/xe/ccy",
    "apparel-eng": "/xe/ccf",
    "arch-mc": "/xe/cap",
    "jewelry-ind": "/xe/cav",
    "jewelry-mc": "/xe/cau",
    "pack-eng": "/xe/cdp",
    "prod-eng": "/xe/cdj",
    "rail-eng": "/xe/cdx",
    "surface-mc": "/xe/car",
}

VISUAL_DEP_MARKERS = (
    "그림과",
    "그림의",
    "그림에서",
    "아래 그림",
    "다음 그림",
    "위 그림",
    "표와 같",
    "아래 표",
    "다음 표",
    "도면",
    "회로도",
    "파형",
)


def fetch_raw(url: str, referer: str | None = None, timeout: int = 15, retries: int = 3) -> bytes:
    hdrs = dict(HEADERS)
    if referer:
        hdrs["Referer"] = referer
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            if attempt >= retries:
                raise
            if err.code == 429:
                ra = err.headers.get("Retry-After") if err.headers else None
                try:
                    wait_s = max(10.0, float(ra)) if ra else float(15 * (attempt + 1))
                except ValueError:
                    wait_s = float(15 * (attempt + 1))
                print(f"  [429] Sleeping {wait_s:.0f}s before retry ({attempt + 1}/{retries})...")
                time.sleep(wait_s)
            else:
                time.sleep(0.8 * (attempt + 1))
        except Exception:
            if attempt >= retries:
                raise
            time.sleep(0.8 * (attempt + 1))
    return b""


def fetch_text(url: str, referer: str | None = None, timeout: int = 15) -> str:
    raw = fetch_raw(url, referer=referer, timeout=timeout)
    for enc in ("utf-8", "cp949", "euc-kr"):
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", "ignore")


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


def find_moducbt_slug(cert_meta: dict, static_cats: list[dict]) -> str | None:
    cid = cert_meta["id"]
    if cid in MODUCBT_SLUG_OVERRIDES:
        return MODUCBT_SLUG_OVERRIDES[cid]

    cname = cert_meta["name"]
    candidates = []
    name_pat = re.compile(rf"(?<![가-힣]){re.escape(cname)}(?![가-힣])")

    for cat in static_cats:
        if cat.get("examType") != "OBJECTIVE":
            continue
        cat_name = cat.get("name") or ""
        slug = cat.get("urlSlug") or ""
        if "실기" in cat_name or "필답" in cat_name or "단순문답" in cat_name or "말따먹기" in cat_name:
            continue
        if cname.endswith("기사") and not cname.endswith("산업기사") and ("산업기사" in cat_name or "산업기사" in slug):
            continue
        if cname.endswith("기능사") and ("산업기사" in cat_name or "산업기사" in slug):
            continue

        if not (name_pat.search(cat_name) or name_pat.search(slug)):
            continue

        score = 0
        if cat_name.startswith(cname):
            score += 50
        if "필기 기출문제" in cat_name or slug.endswith("-필기-기출-과년도-암기장"):
            score += 40
        if (cat.get("user") or {}).get("id") == 1:
            score += 20
        if "필기" in cat_name:
            score += 10
        score += min(10, int(cat.get("examCount") or 0) // 3)
        candidates.append((score, slug))

    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def normalize_modu_round(title: str, exam_id: int) -> tuple[str, tuple[int, int, int]]:
    m = re.search(r"(\d{2,4})년\s*(\d+)회", title)
    if m:
        yr = int(m.group(1))
        if yr < 100:
            yr += 2000
        rnd = int(m.group(2))
        return f"{yr}년 {rnd}회", (yr, rnd, exam_id)
    cleaned = re.sub(r"^\[[^\]]+\]\s*", "", title).strip() or f"기출 #{exam_id}"
    return cleaned[:32], (0, 0, exam_id)


def collect_moducbt_cert(cert_meta: dict, slug: str) -> dict | None:
    cid = cert_meta["id"]
    cat_url = f"https://moducbt.com/mcq/category/{urllib.parse.quote(slug)}"
    try:
        time.sleep(0.85)
        chtml = fetch_text(cat_url)
        nd_m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', chtml)
        if not nd_m:
            return None
        nd = json.loads(nd_m.group(1))
        exams = nd["props"]["pageProps"].get("getExamsByCatgorySlugResponse") or []
    except Exception as exc:
        print(f"  [WARN] moducbt category {cid} ({slug}) failed: {exc}")
        return None

    # Rank candidate exams: recent year/round first, >=40 questions preferred
    ranked = []
    for ex in exams:
        qcnt = int(ex.get("questionCount") or 0)
        if qcnt < 20:
            continue
        title = ex.get("title") or ""
        if "복원중" in title and "기출복원" not in title:
            continue
        rlabel, sort_key = normalize_modu_round(title, int(ex["id"]))
        tier = 1 if qcnt >= 40 else 0
        ranked.append(((tier, sort_key), ex["id"], rlabel))

    ranked.sort(key=lambda x: x[0], reverse=True)

    selected_rounds: list[str] = []
    collected_qs: list[dict] = []
    used_labels: set[str] = set()

    for _, ex_id, rlabel in ranked[:6]:
        if len(selected_rounds) >= 2:
            break
        if rlabel in used_labels:
            continue
        try:
            time.sleep(0.85)
            ehtml = fetch_text(f"https://moducbt.com/exam/solution/{ex_id}")
            end_m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', ehtml)
            if not end_m:
                continue
            end = json.loads(end_m.group(1))
            raw_qs = end["props"]["pageProps"]["initialState"]["mockExam"]["questions"]
        except Exception as exc:
            print(f"  [WARN] moducbt exam {cid} ({ex_id}) failed: {exc}")
            continue

        valid_qs: list[dict] = []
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
            opts = [clean_html_text(o.get("content") or "") for o in raw_opts]
            opts = [re.sub(r"^[①②③④]\s*", "", o).strip() for o in opts]
            if not stem or len(stem) < 4 or any(not o for o in opts):
                continue

            raw_sol = q.get("solution") or ""
            expl = ""
            if raw_sol and not contains_visual_tag(raw_sol) and not q.get("solution_img"):
                expl = clean_html_text(raw_sol)[:450].strip()

            qno = int(q.get("number") or idx)
            while qno in seen_qnos:
                qno += 100
            seen_qnos.add(qno)

            valid_qs.append(
                {
                    "q_no": qno,
                    "round_label": rlabel,
                    "stage": "필기",
                    "period": "CBT",
                    "question_type": "mcq4",
                    "stem": stem,
                    "options": opts,
                    "answer": int(ans),
                    "accuracy": None,
                    "source": f"모두CBT 기출 (exam={ex_id})",
                    "explanation": expl,
                }
            )

        if len(valid_qs) < 20:
            continue

        used_labels.add(rlabel)
        selected_rounds.append(rlabel)
        rnd_idx = len(selected_rounds)
        for q in valid_qs:
            q["qid"] = f"{cid}-r{rnd_idx}-q{q['q_no']}"
            q["round_id"] = rnd_idx
            collected_qs.append(q)

    if not collected_qs:
        return None

    return {
        "cert": cert_meta,
        "question_mode": "mcq4",
        "source_label": f"모두CBT 필기 기출 ({', '.join(selected_rounds)})",
        "rounds": selected_rounds,
        "questions": collected_qs,
    }


def extract_comcbt_answer_key(full_text: str) -> dict[int, int]:
    """Parse answer table on the last page of comcbt 교사용 PDF."""
    tail = full_text[-2500:]
    ans_map: dict[int, int] = {}
    circ = {"①": 1, "②": 2, "③": 3, "④": 4, "❶": 1, "❷": 2, "❸": 3, "❹": 4}
    lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
    for i in range(len(lines) - 1):
        nums = re.findall(r"\d{1,3}", lines[i])
        marks = re.findall(r"[①②③④❶❷❸❹]", lines[i + 1])
        if nums and len(nums) == len(marks):
            for n_s, m_s in zip(nums, marks):
                ans_map[int(n_s)] = circ[m_s]
    return ans_map


def parse_comcbt_pdf(raw_pdf: bytes, round_label: str, post_id: str) -> list[dict]:
    reader = PdfReader(io.BytesIO(raw_pdf))
    full_pages = [p.extract_text() or "" for p in reader.pages]
    full_text = "\n".join(full_pages)
    answer_key = extract_comcbt_answer_key(full_text)

    # Strip header/footer lines and stop before bottom answer table
    clean_lines: list[str] = []
    for ln in full_text.splitlines():
        s = re.sub(r"[\xa0]+", " ", ln).strip()
        if not s:
            continue
        if any(
            skip in s
            for skip in (
                "전자문제집 CBT",
                "www.comcbt.com",
                "최강 자격증 기출문제",
                "오답 및 오탈자가 수정된",
                "PC 버전 및 모바일 버전",
                "교사용/학생용 관리기능",
                "종이 문제집이 아닌",
                "실제 시험에서 사용하는 OMR",
                "기출문제 및 해설집 다운로드",
            )
        ):
            continue
        if "◐" in s and "◑" in s:
            continue
        if re.fullmatch(r"(?:\d{1,3}\s+){4,}\d{1,3}", s):
            break
        clean_lines.append(s)

    joined = "\n".join(clean_lines)
    # Split at question number boundaries
    parts = re.split(r"(?:^|\n)(\d{1,3})\.\s+", joined)
    questions: list[dict] = []
    seen_qnos: set[int] = set()

    circ_pos = {"①": 1, "②": 2, "③": 3, "④": 4, "❶": 1, "❷": 2, "❸": 3, "❹": 4}
    filled = {"❶": 1, "❷": 2, "❸": 3, "❹": 4}

    i = 1
    while i + 1 < len(parts):
        qno = int(parts[i])
        block = parts[i + 1].strip()
        i += 2
        if not (1 <= qno <= 120) or qno in seen_qnos:
            continue

        # Must contain all 4 choices
        m1 = re.search(r"[①❶]", block)
        m2 = re.search(r"[②❷]", block[m1.end():] if m1 else "")
        m3 = re.search(r"[③❸]", block[m1.end() + m2.end():] if (m1 and m2) else "")
        m4 = re.search(r"[④❹]", block[m1.end() + m2.end() + m3.end():] if (m1 and m2 and m3) else "")
        if not (m1 and m2 and m3 and m4):
            continue

        p1 = m1.start()
        p2 = m1.end() + m2.start()
        p3 = m1.end() + m2.end() + m3.start()
        p4 = m1.end() + m2.end() + m3.end() + m4.start()

        stem = re.sub(r"\s+", " ", block[:p1]).strip()
        o1 = re.sub(r"\s+", " ", block[p1 + 1 : p2]).strip()
        o2 = re.sub(r"\s+", " ", block[p2 + 1 : p3]).strip()
        o3 = re.sub(r"\s+", " ", block[p3 + 1 : p4]).strip()
        o4 = re.sub(r"\s+", " ", block[p4 + 1 :]).strip()
        opts = [o1, o2, o3, o4]

        if len(stem) < 6 or any(len(o) < 1 for o in opts):
            continue
        if any(mk in stem for mk in VISUAL_DEP_MARKERS):
            continue

        # Detect filled circle answer
        ans_from_circle = None
        for ch in (block[p1], block[p2], block[p3], block[p4]):
            if ch in filled:
                ans_from_circle = filled[ch]
                break
        ans_from_key = answer_key.get(qno)
        ans = ans_from_circle or ans_from_key
        if ans_from_circle and ans_from_key and ans_from_circle != ans_from_key:
            continue
        if ans not in (1, 2, 3, 4):
            continue

        seen_qnos.add(qno)
        questions.append(
            {
                "q_no": qno,
                "round_label": round_label,
                "stage": "필기",
                "period": "CBT",
                "question_type": "mcq4",
                "stem": stem,
                "options": opts,
                "answer": int(ans),
                "accuracy": None,
                "source": f"전자문제집 CBT (post={post_id})",
                "explanation": "",
            }
        )

    return questions


def collect_comcbt_cert(cert_meta: dict, board_path: str) -> dict | None:
    cid = cert_meta["id"]
    try:
        time.sleep(0.25)
        board_html = fetch_text(f"https://www.comcbt.com{board_path}")
    except Exception as exc:
        print(f"  [WARN] comcbt board {cid} ({board_path}) failed: {exc}")
        return None

    posts = re.findall(
        r'href="(?:https?://www\.comcbt\.com)?(' + re.escape(board_path) + r'/(\d+))"[^>]*>([^<]+)<',
        board_html,
    )
    candidates = []
    for path, pid, title in posts:
        t = htmllib.unescape(title).strip()
        if "복원중" in t:
            continue
        ym = re.search(r"(20\d{2})년\s*\d{2}월\s*\d{2}일(?:\(([^)]+)\))?", t)
        if not ym:
            continue
        yr = ym.group(1)
        rnd_part = ym.group(2) or ""
        rlabel = f"{yr}년 {rnd_part}".strip() if rnd_part else f"{yr}년 기출"
        candidates.append((path, pid, rlabel))

    selected_rounds: list[str] = []
    collected_qs: list[dict] = []
    used_labels: set[str] = set()

    for path, pid, rlabel in candidates[:5]:
        if len(selected_rounds) >= 2:
            break
        if rlabel in used_labels:
            continue
        post_url = f"https://www.comcbt.com{path}"
        try:
            time.sleep(0.25)
            phtml = fetch_text(post_url)
            dls = re.findall(r'href="([^"]*procFileDownload[^"]*)"[^>]*>([^<]*)<', phtml, re.I)
            pdf_link = next(
                (u.replace("&amp;", "&") for u, t in dls if "교사용" in t and t.strip().lower().endswith(".pdf")),
                None,
            )
            if not pdf_link:
                continue
            if pdf_link.startswith("/"):
                pdf_link = "https://www.comcbt.com" + pdf_link
            elif pdf_link.startswith("//"):
                pdf_link = "https:" + pdf_link
            pdf_raw = fetch_raw(pdf_link, referer=post_url, timeout=20)
            if not pdf_raw.startswith(b"%PDF"):
                continue
            qs = parse_comcbt_pdf(pdf_raw, rlabel, pid)
        except Exception as exc:
            print(f"  [WARN] comcbt post {cid} ({post_url}) failed: {exc}")
            continue

        if len(qs) < 15:
            continue

        used_labels.add(rlabel)
        selected_rounds.append(rlabel)
        rnd_idx = len(selected_rounds)
        for q in qs:
            q["qid"] = f"{cid}-r{rnd_idx}-q{q['q_no']}"
            q["round_id"] = rnd_idx
            collected_qs.append(q)

    if not collected_qs:
        return None

    return {
        "cert": cert_meta,
        "question_mode": "mcq4",
        "source_label": f"전자문제집 CBT 교사용 PDF ({', '.join(selected_rounds)})",
        "rounds": selected_rounds,
        "questions": collected_qs,
    }


def rebuild_unified_outputs(banks_by_id: dict[str, dict]) -> None:
    banks = sorted(
        banks_by_id.values(),
        key=lambda b: (b["cert"]["grade_id"], b["cert"]["field_code"], b["cert"]["id"]),
    )

    BANKS_DIR.mkdir(parents=True, exist_ok=True)
    manifest_certs: dict[str, dict] = {}
    grade_counts: dict[str, int] = {}
    grade_q_counts: dict[str, int] = {}

    # Compact v2 search index tables
    cert_table: list[list] = []
    cert_idx_map: dict[str, int] = {}
    round_table: list[list] = []
    round_idx_map: dict[tuple[str, str, str], int] = {}
    search_rows: list[list] = []

    for b in banks:
        c = b["cert"]
        cid = c["id"]
        gid = c["grade_id"]
        qcount = len(b["questions"])
        grade_counts[gid] = grade_counts.get(gid, 0) + 1
        grade_q_counts[gid] = grade_q_counts.get(gid, 0) + qcount

        payload = {
            "meta": {
                "version": "2.7.0",
                "cert_id": cid,
                "bank_type": b.get("bank_type", "past_exam"),
                "question_mode": b["question_mode"],
                "source_label": b["source_label"],
                "rounds": b["rounds"],
                "question_count": qcount,
            },
            "cert": c,
            "questions": b["questions"],
        }
        (BANKS_DIR / f"{cid}.json").write_text(json.dumps(payload, ensure_ascii=False) + "\n", encoding="utf-8")

        manifest_certs[cid] = {
            "id": cid,
            "name": c["name"],
            "grade_id": gid,
            "grade_name": c["grade_name"],
            "field_code": c["field_code"],
            "field_name": c["field_name"],
            "bank_type": b.get("bank_type", "past_exam"),
            "question_mode": b["question_mode"],
            "question_count": qcount,
            "rounds": b["rounds"],
            "source_label": b["source_label"],
            "url": f"./certs/national/index.html?cert={cid}&stage=written",
        }

        c_idx = len(cert_table)
        cert_idx_map[cid] = c_idx
        cert_table.append([cid, gid, c["grade_name"], c["name"]])

        for q in b["questions"]:
            r_key = (q.get("stage") or "필기", q.get("round_label") or "", q.get("period") or "CBT")
            r_idx = round_idx_map.get(r_key)
            if r_idx is None:
                r_idx = len(round_table)
                round_idx_map[r_key] = r_idx
                round_table.append([r_key[0], r_key[1], r_key[2]])

            stem_compact = re.sub(r"\s+", " ", q["stem"])[:65]
            ans_str = ""
            if q.get("answer") and q.get("options"):
                idx = q["answer"] - 1
                opt_val = q["options"][idx] if 0 <= idx < len(q["options"]) else ""
                ans_str = f"정답 {q['answer']}번: {opt_val[:34]}"
            elif q.get("question_type") == "essay":
                ans_str = f"기술사 {q.get('period', '')} 공개 기출"

            search_rows.append(
                [
                    c_idx,
                    r_idx,
                    q["q_no"],
                    q["qid"],
                    stem_compact,
                    ans_str,
                    q.get("accuracy"),
                ]
            )

    by_bank_type: dict[str, int] = {}
    for cinfo in manifest_certs.values():
        bt = cinfo.get("bank_type", "past_exam")
        by_bank_type[bt] = by_bank_type.get(bt, 0) + 1

    manifest = {
        "meta": {
            "version": "2.7.0",
            "total_certs": len(banks),
            "total_questions": len(search_rows),
            "by_grade_certs": grade_counts,
            "by_grade_questions": grade_q_counts,
            "by_bank_type": by_bank_type,
        },
        "certs": manifest_certs,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    search_index = {
        "format": "v2",
        "meta": manifest["meta"],
        "certs": cert_table,
        "rounds": round_table,
        "cols": ["cert_idx", "round_idx", "q_no", "qid", "stem", "answer", "accuracy"],
        "rows": search_rows,
    }
    SEARCH_INDEX_PATH.write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )

    collect_national_exams.write_sqlite_db(banks)
    merge_flagships_into_national.main()
    build_national_catalog.main()


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    all_certs: dict[str, dict] = {}
    for g in catalog["grades"]:
        for item in g["items"]:
            all_certs[item["id"]] = {
                "id": item["id"],
                "name": item["name"],
                "alias": item.get("alias", ""),
                "grade_id": g["id"],
                "grade_name": g["name"],
                "field_code": item["field_code"],
                "field_name": item["field_name"],
                "agency": item["agency"],
                "qnet_url": item["qnet_url"],
            }

    # 1. Preserve all existing bank files
    banks_by_id: dict[str, dict] = {}
    for p in sorted(BANKS_DIR.glob("*.json")):
        if p.name in ("manifest.json", "search_index.json"):
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        cid = data["meta"]["cert_id"]
        banks_by_id[cid] = {
            "cert": data["cert"],
            "bank_type": data["meta"].get("bank_type", "past_exam"),
            "question_mode": data["meta"]["question_mode"],
            "source_label": data["meta"]["source_label"],
            "rounds": data["meta"]["rounds"],
            "questions": data["questions"],
        }

    before_live = len(banks_by_id) + len(FLAGSHIP_IDS)
    missing_ids = [cid for cid in all_certs if cid not in banks_by_id and cid not in FLAGSHIP_IDS]
    print(f"Baseline: {before_live} Live ({len(banks_by_id)} banks + {len(FLAGSHIP_IDS)} flagships), Missing: {len(missing_ids)}")

    added_by_source: dict[str, list[str]] = {"Q-Net": [], "moducbt": [], "comcbt": []}

    # 2. Collector A: Q-Net PE alias (mech-pe <- 기계기술사)
    if "mech-pe" in missing_ids:
        print("Collector A: Scanning Q-Net code=1203 for mech-pe (기계기술사 통합)...")
        pe_cands = collect_national_exams.collect_qnet_pe_index({"mech-pe": all_certs["mech-pe"]})
        if "mech-pe" in pe_cands:
            res = collect_national_exams.collect_pe_cert("mech-pe", all_certs["mech-pe"], pe_cands["mech-pe"])
            if res:
                res["source_label"] = res["source_label"].replace(")", " · 기계기술사 통합 기준)")
                banks_by_id["mech-pe"] = res
                added_by_source["Q-Net"].append("mech-pe")
                print(f"  + Q-Net: mech-pe ({len(res['questions'])} Qs)")

    still_missing = [cid for cid in missing_ids if cid not in banks_by_id]

    # 3. Collector B: moducbt.com (robots.txt Allow: /)
    print(f"Collector B: Fetching moducbt catalog for {len(still_missing)} remaining certs...")
    modu_targets: list[tuple[dict, str]] = []
    try:
        home_html = fetch_text("https://moducbt.com/")
        nd_m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', home_html)
        static_cats = json.loads(nd_m.group(1))["props"]["pageProps"]["staticCategories"] if nd_m else []
        for cid in still_missing:
            slug = find_moducbt_slug(all_certs[cid], static_cats)
            if slug:
                modu_targets.append((all_certs[cid], slug))
        print(f"  Matched {len(modu_targets)} missing certs on moducbt.com")
    except Exception as exc:
        print(f"  [WARN] moducbt homepage fetch failed: {exc}")

    if modu_targets:
        for meta, slug in modu_targets:
            cid = meta["id"]
            try:
                res = collect_moducbt_cert(meta, slug)
                if res:
                    banks_by_id[cid] = res
                    added_by_source["moducbt"].append(cid)
                    print(f"  + moducbt: {cid} ({len(res['questions'])} Qs)")
            except Exception as exc:
                print(f"  [WARN] moducbt worker {cid}: {exc}")

    # 4. Collector C: comcbt.com 교사용 PDF (robots.txt Allow: /)
    com_targets = [
        (all_certs[cid], COMCBT_BOARD_MAP[cid])
        for cid in missing_ids
        if cid not in banks_by_id and cid in COMCBT_BOARD_MAP
    ]
    print(f"Collector C: Collecting comcbt PDFs for {len(com_targets)} remaining certs...")
    for meta, bpath in com_targets:
        res = collect_comcbt_cert(meta, bpath)
        if res:
            banks_by_id[meta["id"]] = res
            added_by_source["comcbt"].append(meta["id"])
            print(f"  + comcbt: {meta['id']} ({len(res['questions'])} Qs)")
        else:
            print(f"  - comcbt skipped/insufficient: {meta['id']}")

    # 5. Rebuild manifest, compact v2 search index, SQLite DB, and catalog
    print("Rebuilding unified outputs (manifest, v2 search_index, SQLite DB, catalog)...")
    rebuild_unified_outputs(banks_by_id)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    remaining = sorted(cid for cid in all_certs if cid not in banks_by_id and cid not in FLAGSHIP_IDS)
    print("\n=== v2.6.0 SUPPLEMENT SUMMARY ===")
    print(f"Before Live: {before_live} -> After Live: {manifest['meta']['total_certs']} / {len(all_certs)}")
    print(f"Total Questions (manifest/DB): {manifest['meta']['total_questions']}")
    print(f"By Grade Certs: {manifest['meta']['by_grade_certs']}")
    print(f"By Grade Qs: {manifest['meta']['by_grade_questions']}")
    for src, cids in added_by_source.items():
        print(f"Added from {src} ({len(cids)}): {sorted(cids)}")
    print(f"Remaining Catalog-Only ({len(remaining)}): {remaining}")
    print(f"search_index.json size: {SEARCH_INDEX_PATH.stat().st_size // 1024} KB")
    print(f"national_exams.db size: {DB_PATH.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
