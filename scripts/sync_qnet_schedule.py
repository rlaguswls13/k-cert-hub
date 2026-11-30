#!/usr/bin/env python3
"""
Q-Net National Certification Catalog & Annual Exam Schedule Sync/Verification Utility.

Usage:
  py scripts/sync_qnet_schedule.py --verify
  py scripts/sync_qnet_schedule.py --scaffold-year 2028
  QNET_API_KEY=... py scripts/sync_qnet_schedule.py --fetch-openapi --year 2028 --jmcd 1320
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "national_certs.json"
MANIFEST_PATH = ROOT / "data" / "schedule_manifest.json"
OPENAPI_URL = "https://apis.data.go.kr/B490007/qualExamSchd/getQualExamSchdList"


def verify_all() -> int:
    errors: list[str] = []

    if not CATALOG_PATH.exists():
        errors.append(f"Missing {CATALOG_PATH}")
        catalog = None
    else:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        fields = catalog.get("occupational_fields", [])
        if len(fields) != 26:
            errors.append(f"Expected 26 occupational_fields, got {len(fields)}")
        grades = catalog.get("grades", [])
        expected_grades = ["pe", "mc", "eng", "ind", "tech"]
        actual_grades = [g.get("id") for g in grades]
        if actual_grades != expected_grades:
            errors.append(f"Grade IDs mismatch: expected {expected_grades}, got {actual_grades}")

        seen_ids: set[str] = set()
        for g in grades:
            for item in g.get("items", []):
                cid = item.get("id", "")
                if not cid or cid in seen_ids:
                    errors.append(f"Duplicate or empty cert id: {cid}")
                seen_ids.add(cid)
                for st in item.get("stages", []):
                    if st.get("rdb_status") == "live":
                        url = st.get("url", "").split("#")[0].split("?")[0].lstrip("./")
                        if not url or not (ROOT / url).exists():
                            errors.append(f"Broken live RDB URL on {cid}: {st.get('url')}")

    if not MANIFEST_PATH.exists():
        errors.append(f"Missing {MANIFEST_PATH}")
        manifest = None
    else:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for yentry in manifest.get("years", []):
            rel = yentry.get("file", "").lstrip("./")
            fpath = ROOT / rel
            if not fpath.exists():
                errors.append(f"Manifest year file missing: {fpath}")
                continue
            sched = json.loads(fpath.read_text(encoding="utf-8"))
            events = sched.get("events", [])
            if not events:
                errors.append(f"No events in {fpath}")
            seen_ev: set[str] = set()
            for ev in events:
                ev_id = ev.get("id", "")
                if not ev_id or ev_id in seen_ev:
                    errors.append(f"Duplicate or empty event id: {ev_id}")
                seen_ev.add(ev_id)
                try:
                    sd = dt.date.fromisoformat(ev["start_date"])
                    ed = dt.date.fromisoformat(ev["end_date"])
                    if sd > ed:
                        errors.append(f"Date inversion in {ev_id}: {sd} > {ed}")
                except Exception as exc:
                    errors.append(f"Invalid ISO date in {ev_id}: {exc}")
                if ev.get("stage") not in ("필기", "실기", "면접"):
                    errors.append(f"Invalid stage in {ev_id}: {ev.get('stage')}")
                if ev.get("event_type") not in ("apply", "exam", "result"):
                    errors.append(f"Invalid event_type in {ev_id}: {ev.get('event_type')}")

    if errors:
        print("VERIFICATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"VERIFICATION OK: catalog({catalog['meta']['total_items']} items, "
        f"{catalog['meta']['grade_count']} grades, {catalog['meta']['field_count']} fields), "
        f"manifest({len(manifest['years'])} year files)"
    )
    return 0


def scaffold_year(year: int) -> None:
    target = ROOT / "data" / f"qnet_schedule_{year}.json"
    if target.exists():
        print(f"Already exists: {target}")
        return
    base = json.loads((ROOT / "data" / "qnet_schedule_2027.json").read_text(encoding="utf-8"))
    scaffold = {
        "meta": {
            "year": year,
            "source": f"한국산업인력공단(Q-Net) {year}년도 국가기술자격검정 시행계획 (작성 대기)",
            "source_url": base["meta"]["source_url"],
            "verified_at": dt.date.today().isoformat(),
            "timezone": "Asia/Seoul",
            "notes": base["meta"]["notes"],
        },
        "schedule_groups": base["schedule_groups"],
        "events": [],
    }
    target.write_text(json.dumps(scaffold, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Scaffolded {target}. Populate events from Q-Net announcement or --fetch-openapi, then register in schedule_manifest.json.")


def fetch_openapi(year: int, jmcd: str, qualgb: str) -> None:
    api_key = os.environ.get("QNET_API_KEY", "").strip()
    if not api_key:
        print("ERROR: QNET_API_KEY environment variable is required for data.go.kr OpenAPI.", file=sys.stderr)
        sys.exit(2)
    params = urllib.parse.urlencode(
        {
            "serviceKey": api_key,
            "numOfRows": "50",
            "pageNo": "1",
            "dataFormat": "json",
            "implYy": str(year),
            "qualgbCd": qualgb,
            "jmCd": jmcd,
        }
    )
    url = f"{OPENAPI_URL}?{params}"
    with urllib.request.urlopen(url, timeout=15) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    out = ROOT / "data" / f"qnet_raw_{year}_{jmcd}.json"
    out.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved raw OpenAPI response to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Q-Net National Cert Catalog & Schedule Manager")
    parser.add_argument("--verify", action="store_true", help="Validate national_certs.json and schedule JSON files")
    parser.add_argument("--scaffold-year", type=int, help="Create an empty schedule template for YYYY")
    parser.add_argument("--fetch-openapi", action="store_true", help="Fetch raw exam schedule from data.go.kr OpenAPI")
    parser.add_argument("--year", type=int, default=2027)
    parser.add_argument("--jmcd", type=str, default="1320")
    parser.add_argument("--qualgb", type=str, default="T")
    args = parser.parse_args()

    if args.scaffold_year:
        scaffold_year(args.scaffold_year)
    if args.fetch_openapi:
        fetch_openapi(args.year, args.jmcd, args.qualgb)
    if args.verify or (not args.scaffold_year and not args.fetch_openapi):
        sys.exit(verify_all())


if __name__ == "__main__":
    main()
