#!/usr/bin/env python3
"""
Collect real, publicly available Korean National Technical Certification past exam questions
across all 5 grades (기술사, 기능장, 기사, 산업기사, 기능사) and ingest them into:
  - data/national_exams.db (SQLite RDB)
  - data/national_banks/<cert_id>.json (Per-cert JSON for certs/national/index.html)
  - data/national_banks/search_index.json (Compact index for main Unified Search)
  - data/national_banks/manifest.json (Live stats merged by build_national_catalog.py)

Sources:
  1. Q-Net 기술사 기출문제 게시판 (code=1203, 공공누리 제137~140회 공식 문제지 PDF)
  2. 도타비 문제은행 (https://www.gunsys.com/q/, robots.txt Allow: /) - 텍스트 완결형 CBT 기출만 선별
"""
from __future__ import annotations

import concurrent.futures
import html as htmllib
import io
import json
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "national_certs.json"
DB_PATH = ROOT / "data" / "national_exams.db"
BANKS_DIR = ROOT / "data" / "national_banks"
MANIFEST_PATH = BANKS_DIR / "manifest.json"
SEARCH_INDEX_PATH = BANKS_DIR / "search_index.json"

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KCertHub/2.3"}

# Explicit gunsys midCode -> national_certs.json cert_id (excluding flagship 'eip' which has dedicated RDBs)
GUNSYS_TO_CERT_ID: dict[str, str] = {
    # 기능장 (mc)
    "1610": "gas-mc",
    "1620": "pipe-mc",
    "1630": "energy-mc",
    "1640": "haz-mc",
    "1650": "elec-mc",
    # 기사 (eng)
    "1011": "comp-sys-eng",
    "1020": "elec-eng",
    "1021": "eleccon-eng",
    "1025": "indsafe-eng",
    "1027": "equip-eng",
    "1040": "fire-me-eng",
    "1041": "fire-el-eng",
    "1042": "solar-eng",
    "1045": "forest-eng",
    "1050": "gas-eng",
    "1053": "air-eng",
    "1054": "consafe-eng",
    "1055": "arch-eng",
    "1060": "auto-eng",
    "1065": "color-eng",
    # 산업기사 (ind)
    "1110": "eip-ind",
    "1111": "oa-ind",
    "1120": "elec-ind",
    "1121": "eleccon-ind",
    "1125": "indsafe-ind",
    "1130": "fire-me-ind",
    "1131": "fire-el-ind",
    "1135": "haz-ind",
    "1142": "solar-ind",
    "1145": "forest-ind",
    "1150": "gas-ind",
    "1151": "weld-ind",
    "1153": "air-ind",
    "1154": "consafe-ind",
    "1155": "arch-ind",
    "1157": "land-ind",
    "1160": "auto-ind",
    "1165": "color-ind",
    "1180": "hvac-ind",
    "1185": "mdes-ind",
    "1186": "mech-maint-ind",
    # 기능사 (tech)
    "1210": "prog-tech",
    "1211": "ieo-tech",
    "1212": "cg-tech",
    "1213": "web-tech",
    "1214": "dtp-tech",
    "1220": "kcook-tech",
    "1221": "bakery-tech",
    "1222": "bread-tech",
    "1225": "bar-tech",
    "1226": "rt-tech",
    "1227": "mt-tech",
    "1228": "ut-tech",
    "1229": "pt-tech",
    "1230": "fork-tech",
    "1231": "excav-tech",
    "1235": "crane-tech",
    "1240": "cadarch-tech",
    "1241": "cadmech-tech",
    "1242": "cadcivil-tech",
    "1243": "int-tech",
    "1245": "lathe-tech",
    "1246": "mill-tech",
    "1247": "ecad-tech",
    "1248": "elx-tech",
    "1249": "embed-tech",
    "1250": "elec-tech",
    "1251": "hvac-tech",
    "1252": "gas-tech",
    "1253": "energy-tech",
    "1254": "haz-tech",
    "1255": "weld-tech",
    "1256": "sweld-tech",
    "1257": "env-tech",
    "1258": "laundry-tech",
    "1259": "pneu-tech",
    "1260": "auto-tech",
    "1261": "equip-tech",
    "1262": "autopaint-tech",
    "1263": "autobody-tech",
    "1264": "elev-tech",
    "1265": "land-tech",
    "1266": "flower-tech",
    "1267": "forest-tech",
    "1270": "agri-mech-tech",
    "1272": "org-tech",
    "1273": "seed-tech",
    "1275": "aero-tech",
    "1276": "airframe-tech",
    "1279": "solar-tech",
    "1510": "hair-tech",
    "1511": "skin-tech",
    "1512": "nail-tech",
}

PE_NAME_ALIASES = {
    "품질관리기술사": "품질경영기술사",
    "건설기계기술사": "",
    "기계기술사": "기계제작기술사",
}


def fetch_bytes(url: str, data: bytes | None = None, timeout: int = 12, retries: int = 2) -> bytes:
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception:
            if attempt >= retries:
                raise
            time.sleep(0.4 * (attempt + 1))
    return b""


def clean_html_fragment(raw_html: str) -> str:
    # Remove rate span and answer links formatting
    s = re.sub(r"<span[^>]*class=['\"]?rightRate['\"]?[^>]*>.*?</span>", "", raw_html, flags=re.I | re.S)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</(?:div|p|tr|li)>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = htmllib.unescape(s)
    lines = [re.sub(r"[ \t\xa0]+", " ", ln).strip() for ln in s.splitlines()]
    cleaned = "\n".join(ln for ln in lines if ln)
    return cleaned.strip()


def parse_gunsys_exam(uid: str) -> tuple[str, list[dict]]:
    url = f"https://www.gunsys.com/q/qpass_takeExam.php?examUid={uid}"
    body = fetch_bytes(url, timeout=12).decode("utf-8", errors="ignore")

    title_m = re.search(r"<title>(.*?)</title>", body, re.S)
    raw_title = htmllib.unescape(title_m.group(1)).strip() if title_m else f"기출문제 #{uid}"
    raw_title = re.sub(r"^도타비 문제은행\s*::\s*", "", raw_title).strip()
    round_label = raw_title
    rm = re.search(r"(\d{4}년\s*\d+회)", raw_title)
    if rm:
        round_label = rm.group(1)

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

    questions: list[dict] = []
    for m in block_pat.finditer(body):
        qno_str, raw_stem, raw_c1, raw_c2, raw_c3, raw_c4 = m.groups()
        ans_val = ans_map.get(qno_str, "")
        if ans_val not in ("1", "2", "3", "4"):
            continue
        combined_raw = raw_stem + raw_c1 + raw_c2 + raw_c3 + raw_c4
        if "<img" in combined_raw.lower():
            continue

        acc_m = re.search(r"\[정답률:\s*(\d+)%\]", raw_stem)
        accuracy = int(acc_m.group(1)) if acc_m else None

        stem = clean_html_fragment(raw_stem)
        opts = []
        for idx, raw_opt in enumerate((raw_c1, raw_c2, raw_c3, raw_c4), start=1):
            opt_txt = clean_html_fragment(raw_opt)
            opt_txt = re.sub(r"^[①②③④]\s*", "", opt_txt).strip()
            opts.append(opt_txt)

        if not stem or len(stem) < 4 or any(not o for o in opts):
            continue

        questions.append(
            {
                "q_no": int(qno_str),
                "round_label": round_label,
                "stage": "필기",
                "period": "CBT",
                "question_type": "mcq4",
                "stem": stem,
                "options": opts,
                "answer": int(ans_val),
                "accuracy": accuracy,
                "source": f"도타비 CBT (examUid={uid})",
            }
        )
    return round_label, questions


def collect_gunsys_cert(mid: str, cert_meta: dict) -> dict | None:
    list_url = f"https://www.gunsys.com/q/index.php?midCode={mid}"
    try:
        list_html = fetch_bytes(list_url, timeout=12).decode("utf-8", errors="ignore")
    except Exception as exc:
        print(f"  [WARN] gunsys list failed {cert_meta['id']} ({mid}): {exc}")
        return None

    uids: list[str] = []
    seen = set()
    for u in re.findall(r"qpass_takeExam\.php\?examUid=(\d+)", list_html):
        if u not in seen:
            seen.add(u)
            uids.append(u)

    selected_rounds: list[str] = []
    collected_qs: list[dict] = []
    used_labels: set[str] = set()

    for uid in uids[:5]:
        if len(selected_rounds) >= 2:
            break
        try:
            time.sleep(0.05)
            rlabel, qs = parse_gunsys_exam(uid)
            if len(qs) < 15 or rlabel in used_labels:
                continue
            used_labels.add(rlabel)
            selected_rounds.append(rlabel)
            for idx, q in enumerate(qs):
                q["qid"] = f"{cert_meta['id']}-r{len(selected_rounds)}-q{q['q_no']}"
                q["round_id"] = len(selected_rounds)
                collected_qs.append(q)
        except Exception as exc:
            print(f"  [WARN] gunsys exam {uid} failed: {exc}")

    if not collected_qs:
        return None

    return {
        "cert": cert_meta,
        "question_mode": "mcq4",
        "source_label": f"국가기술자격 CBT 기출 ({', '.join(selected_rounds)})",
        "rounds": selected_rounds,
        "questions": collected_qs,
    }


def collect_qnet_pe_index(pe_certs: dict[str, dict]) -> dict[str, list[tuple[str, str, str]]]:
    """Scan Q-Net code=1203 pages 1..30 and map exact PE cert_id -> list of (round_num, artlSeq, title)."""
    by_name = {c["name"]: cid for cid, c in pe_certs.items()}
    matched: dict[str, list[tuple[int, str, str]]] = {}

    for page in range(1, 31):
        url = (
            "https://www.q-net.or.kr/cst006.do?"
            f"id=cst00601s01&gSite=Q&gId=&page={page}&schText=&schType=&brdId=Q006&code=1203"
        )
        try:
            body = fetch_bytes(url, timeout=12).decode("utf-8", errors="ignore")
        except Exception:
            break
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)
        for r in rows:
            m_seq = re.search(r"goNext\('(\d+)'", r)
            if not m_seq:
                continue
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r)).strip()
            m_title = re.search(r"제(\d+)회\s+([가-힣A-Za-z0-9·()]+기술사)\s+문제지", txt)
            if not m_title:
                continue
            rnd = int(m_title.group(1))
            cname = m_title.group(2).strip()
            cname = PE_NAME_ALIASES.get(cname, cname)
            if not cname or cname == "정보관리기술사":
                continue
            cid = by_name.get(cname)
            if cid:
                matched.setdefault(cid, []).append((rnd, m_seq.group(1), f"제{rnd}회 {cname}"))
        time.sleep(0.05)

    for cid in matched:
        matched[cid].sort(key=lambda x: x[0], reverse=True)
    return matched


def parse_pe_pdf_bytes(raw: bytes, cert_id: str, round_no: int) -> list[dict]:
    reader = PdfReader(io.BytesIO(raw))
    questions: list[dict] = []
    period_num = 0

    for page_idx, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        # Detect period transitions only on pages with the Q-Net exam instruction header
        if "13문제 중 10문제" in txt:
            period_num = 1
        elif "6문제 중 4문제" in txt:
            period_num = 2 if period_num < 2 else min(4, period_num + 1)
        elif period_num == 0:
            period_num = min(4, page_idx + 1)

        # Remove boilerplate header/footer lines strictly without dropping real questions
        lines = []
        for ln in txt.splitlines():
            s = ln.strip()
            if not s:
                continue
            if any(
                skip in s
                for skip in (
                    "국가기술자격 기술사 시험문제",
                    "채점기준및기준답안은",
                    "수험자 응시 종목 일치 여부",
                    "시험시간:",
                )
            ):
                continue
            if s in ("분", "야", "수험", "번호", "성", "명", "수험번호", "성명") or s.startswith("야 ") or "수험번호" in s:
                continue
            if re.fullmatch(r"\d+\s*-\s*\d+", s):
                continue
            if s.startswith("※"):
                continue
            if re.fullmatch(r"(?:분\s*야|종목|기술사|[가-힣]+기술사)", s):
                continue
            lines.append(s)

        # Split numbered items cleanly at line starts "1.", "2.", ..., "13."
        cur_qno = None
        cur_buf: list[str] = []
        for ln in lines:
            qm = re.match(r"^(\d{1,2})\.\s*(.+)$", ln)
            if qm and 1 <= int(qm.group(1)) <= 13:
                if cur_qno is not None and cur_buf:
                    stem = "\n".join(cur_buf).strip()
                    if len(stem) >= 4:
                        questions.append(
                            {
                                "qid": f"{cert_id}-r{round_no}-p{period_num}-q{cur_qno}",
                                "round_id": round_no,
                                "round_label": f"제{round_no}회",
                                "stage": "필기",
                                "period": f"{period_num}교시",
                                "q_no": cur_qno,
                                "question_type": "essay",
                                "stem": stem,
                                "options": [],
                                "answer": None,
                                "accuracy": None,
                                "source": f"Q-Net 공식 문제지 PDF (제{round_no}회 {period_num}교시)",
                            }
                        )
                cur_qno = int(qm.group(1))
                cur_buf = [qm.group(2).strip()]
            elif cur_qno is not None:
                cur_buf.append(ln)

        if cur_qno is not None and cur_buf:
            stem = "\n".join(cur_buf).strip()
            if len(stem) >= 4:
                questions.append(
                    {
                        "qid": f"{cert_id}-r{round_no}-p{period_num}-q{cur_qno}",
                        "round_id": round_no,
                        "round_label": f"제{round_no}회",
                        "stage": "필기",
                        "period": f"{period_num}교시",
                        "q_no": cur_qno,
                        "question_type": "essay",
                        "stem": stem,
                        "options": [],
                        "answer": None,
                        "accuracy": None,
                        "source": f"Q-Net 공식 문제지 PDF (제{round_no}회 {period_num}교시)",
                    }
                )
    # Deduplicate preserving order
    seen_qids = set()
    uniq = []
    for q in questions:
        if q["qid"] not in seen_qids:
            seen_qids.add(q["qid"])
            uniq.append(q)
    return uniq


def collect_pe_cert(cid: str, cert_meta: dict, candidates: list[tuple[int, str, str]]) -> dict | None:
    collected_qs: list[dict] = []
    selected_rounds: list[str] = []

    for rnd, artl_seq, _ in candidates[:3]:
        try:
            post_data = urllib.parse.urlencode(
                {
                    "id": "cst00602",
                    "gSite": "Q",
                    "gId": "",
                    "artlSeq": artl_seq,
                    "brdId": "Q006",
                    "code": "1203",
                    "page": "1",
                }
            ).encode("utf-8")
            detail_html = fetch_bytes("https://www.q-net.or.kr/cst006.do", data=post_data, timeout=12).decode(
                "utf-8", errors="ignore"
            )
            fm = re.search(
                r"fileDown\('([^']+)',\s*'([^']+\.pdf)',\s*'(\d+)',\s*'(\d+)'\)",
                detail_html,
                re.I,
            )
            if not fm:
                continue
            fpath, fname, fseq, aseq = fm.groups()
            dl_params = urllib.parse.urlencode(
                {
                    "id": "cst00602s01",
                    "gSite": "Q",
                    "gId": "",
                    "fileCode": "R001",
                    "filePath": fpath,
                    "fileName": fname,
                    "fileSeq": fseq,
                    "artlSeq": aseq,
                    "href": "0",
                }
            )
            pdf_raw = fetch_bytes("https://www.q-net.or.kr/cst006.do?" + dl_params, timeout=15)
            if not pdf_raw.startswith(b"%PDF"):
                continue
            qs = parse_pe_pdf_bytes(pdf_raw, cid, rnd)
            if len(qs) >= 15:
                selected_rounds.append(f"제{rnd}회")
                collected_qs.extend(qs)
            time.sleep(0.05)
        except Exception as exc:
            print(f"  [WARN] Q-Net PE {cid} round {rnd} failed: {exc}")

    if not collected_qs:
        return None

    return {
        "cert": cert_meta,
        "question_mode": "essay",
        "source_label": f"Q-Net 공식 기출문제 PDF ({', '.join(selected_rounds)} · 공공누리)",
        "rounds": selected_rounds,
        "questions": collected_qs,
    }


def write_sqlite_db(banks: list[dict]) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE certifications (
            cert_id TEXT PRIMARY KEY,
            grade_id TEXT NOT NULL,
            grade_name TEXT NOT NULL,
            field_code TEXT NOT NULL,
            field_name TEXT NOT NULL,
            name TEXT NOT NULL,
            agency TEXT NOT NULL,
            question_mode TEXT NOT NULL,
            source_label TEXT NOT NULL,
            question_count INTEGER NOT NULL
        );
        CREATE TABLE questions (
            qid TEXT PRIMARY KEY,
            cert_id TEXT NOT NULL,
            round_label TEXT NOT NULL,
            stage TEXT NOT NULL,
            period TEXT NOT NULL,
            q_no INTEGER NOT NULL,
            question_type TEXT NOT NULL,
            stem TEXT NOT NULL,
            options_json TEXT NOT NULL,
            answer INTEGER,
            accuracy INTEGER,
            source TEXT NOT NULL,
            explanation TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (cert_id) REFERENCES certifications(cert_id)
        );
        CREATE INDEX idx_q_cert ON questions(cert_id);
        CREATE INDEX idx_c_grade ON certifications(grade_id);
        CREATE INDEX idx_c_field ON certifications(field_code);
        """
    )
    for b in banks:
        c = b["cert"]
        cur.execute(
            "INSERT INTO certifications VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                c["id"],
                c["grade_id"],
                c["grade_name"],
                c["field_code"],
                c["field_name"],
                c["name"],
                c["agency"],
                b["question_mode"],
                b["source_label"],
                len(b["questions"]),
            ),
        )
        cur.executemany(
            "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    q["qid"],
                    c["id"],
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
                    q.get("explanation", ""),
                )
                for q in b["questions"]
            ],
        )
    conn.commit()
    check = cur.execute("PRAGMA integrity_check").fetchone()[0]
    conn.close()
    assert check == "ok", f"SQLite integrity check failed: {check}"


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    all_certs: dict[str, dict] = {}
    pe_certs: dict[str, dict] = {}
    for g in catalog["grades"]:
        for item in g["items"]:
            meta = {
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
            all_certs[item["id"]] = meta
            if g["id"] == "pe":
                pe_certs[item["id"]] = meta

    print("1/3 Scanning Q-Net 기술사 PDF board (code=1203)...")
    pe_candidates = collect_qnet_pe_index(pe_certs)
    print(f"    Matched {len(pe_candidates)} 기술사 certifications on Q-Net")

    banks: list[dict] = []

    print("2/3 Collecting Q-Net 기술사 PDFs + 도타비 CBT past exams...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        pe_futures = {
            pool.submit(collect_pe_cert, cid, pe_certs[cid], pe_candidates[cid]): cid
            for cid in sorted(pe_candidates)
        }
        cbt_futures = {
            pool.submit(collect_gunsys_cert, mid, all_certs[cid]): cid
            for mid, cid in GUNSYS_TO_CERT_ID.items()
            if cid in all_certs
        }

        for fut in concurrent.futures.as_completed(pe_futures):
            res = fut.result()
            if res:
                banks.append(res)

        for fut in concurrent.futures.as_completed(cbt_futures):
            res = fut.result()
            if res:
                banks.append(res)

    banks.sort(key=lambda b: (b["cert"]["grade_id"], b["cert"]["field_code"], b["cert"]["id"]))

    BANKS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove stale bank JSONs before writing fresh ones
    for old in BANKS_DIR.glob("*.json"):
        old.unlink()

    manifest_certs = {}
    search_rows = []
    grade_counts: dict[str, int] = {}
    grade_q_counts: dict[str, int] = {}

    for b in banks:
        c = b["cert"]
        cid = c["id"]
        gid = c["grade_id"]
        qcount = len(b["questions"])
        grade_counts[gid] = grade_counts.get(gid, 0) + 1
        grade_q_counts[gid] = grade_q_counts.get(gid, 0) + qcount

        payload = {
            "meta": {
                "version": "2.5.0",
                "cert_id": cid,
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
            "question_mode": b["question_mode"],
            "question_count": qcount,
            "rounds": b["rounds"],
            "source_label": b["source_label"],
            "url": f"./certs/national/index.html?cert={cid}&stage=written",
        }

        for q in b["questions"]:
            stem_compact = re.sub(r"\s+", " ", q["stem"])[:75]
            ans_str = ""
            if q["answer"] and q["options"]:
                idx = q["answer"] - 1
                opt_val = q["options"][idx] if 0 <= idx < len(q["options"]) else ""
                ans_str = f"정답 {q['answer']}번: {opt_val[:38]}"
            elif q["question_type"] == "essay":
                ans_str = f"기술사 {q['period']} 공개 기출"

            search_rows.append(
                [
                    cid,
                    gid,
                    c["grade_name"],
                    c["name"],
                    q["stage"],
                    q["round_label"],
                    q["period"],
                    q["q_no"],
                    q["qid"],
                    stem_compact,
                    ans_str,
                    q["accuracy"],
                ]
            )

    manifest = {
        "meta": {
            "version": "2.5.0",
            "total_certs": len(banks),
            "total_questions": len(search_rows),
            "by_grade_certs": grade_counts,
            "by_grade_questions": grade_q_counts,
        },
        "certs": manifest_certs,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    search_index = {
        "meta": manifest["meta"],
        "cols": ["cert_id", "grade_id", "grade_name", "cert_name", "stage", "round", "period", "q_no", "qid", "stem", "answer", "accuracy"],
        "rows": search_rows,
    }
    SEARCH_INDEX_PATH.write_text(json.dumps(search_index, ensure_ascii=False) + "\n", encoding="utf-8")

    print("3/3 Building master SQLite RDB data/national_exams.db...")
    write_sqlite_db(banks)

    # Also merge the 4 dedicated flagship national certs (itpe, eip, isec, bda) into DB + manifest
    import merge_flagships_into_national
    merge_flagships_into_national.main()

    print(
        f"DONE: Collected {len(banks)} certs, {len(search_rows)} questions\n"
        f"  Certs by grade: {grade_counts}\n"
        f"  Questions by grade: {grade_q_counts}\n"
        f"  search_index.json size: {SEARCH_INDEX_PATH.stat().st_size // 1024} KB\n"
        f"  national_exams.db size: {DB_PATH.stat().st_size // 1024} KB"
    )


if __name__ == "__main__":
    main()
