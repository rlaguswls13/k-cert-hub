"""Stop a seed-based RDB build before it overwrites a larger question bank.

The per-cert build_*_rdb.py scripts rebuild the DB, SQL dump and JSON export from
their own seed data. Questions added later (e.g. v2.8.0) live only in the exports,
so a rebuild from an older seed would silently drop them.
"""
import json
import os
import sqlite3
import sys


SEED_HINT = "새 문항을 시드에 먼저 추가하세요. 일부러 줄이려면 위 파일을 백업해 옮긴 뒤 다시 실행하세요."


def ensure_no_question_loss(json_path, db_path, new_count, hint=SEED_HINT):
    """Exit without writing if new_count is below what the JSON export or DB holds."""
    current = {}
    try:
        if os.path.exists(json_path):
            with open(json_path, encoding="utf-8") as f:
                current[json_path] = len(json.load(f)["questions"])
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            try:
                current[db_path] = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
            finally:
                conn.close()
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as e:
        sys.exit(f"빌드 중단: 기존 문항 수를 확인할 수 없어 아무것도 쓰지 않았습니다. ({e!r})")

    larger = {p: n for p, n in current.items() if n > new_count}
    if larger:
        detail = "\n".join(f"  - {p}: {n}문항" for p, n in larger.items())
        sys.exit(
            f"빌드 중단: 이 스크립트가 만들 문항은 {new_count}개로 기존보다 적어 아무것도 쓰지 않았습니다.\n"
            f"{detail}\n"
            f"{hint}"
        )
