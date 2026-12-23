#!/usr/bin/env python3
"""Idempotently inject or verify manual AdSense side-rail assets across all HTML pages."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "data" / "adsense_config.json"
EXCLUDED_DIRS = {"wiki", ".git", "node_modules", "__pycache__"}
EXPECTED_HTML_COUNT = 17

HEAD_START = "<!-- kcert-adsense-rails:head:start -->"
HEAD_END = "<!-- kcert-adsense-rails:head:end -->"
BODY_START = "<!-- kcert-adsense-rails:body:start -->"
BODY_END = "<!-- kcert-adsense-rails:body:end -->"

HEAD_BLOCK_RE = re.compile(
    r"[ \t]*" + re.escape(HEAD_START) + r".*?" + re.escape(HEAD_END) + r"[ \t]*\r?\n?",
    re.DOTALL,
)
BODY_BLOCK_RE = re.compile(
    r"[ \t]*" + re.escape(BODY_START) + r".*?" + re.escape(BODY_END) + r"[ \t]*\r?\n?",
    re.DOTALL,
)


def discover_html_files() -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
        for fname in sorted(filenames):
            if fname.lower().endswith(".html"):
                found.append(Path(dirpath) / fname)
    return sorted(found, key=lambda p: p.relative_to(ROOT).as_posix())


def compute_root_prefix(html_path: Path) -> str:
    rel_parent = html_path.parent.relative_to(ROOT)
    parts = [p for p in rel_parent.parts if p and p != "."]
    if not parts:
        return "./"
    return "../" * len(parts)


def detect_newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def build_head_block(client: str, root_prefix: str, nl: str) -> str:
    return (
        f"  {HEAD_START}{nl}"
        f'  <meta name="google-adsense-account" content="{client}" />{nl}'
        f'  <link rel="stylesheet" href="{root_prefix}assets/adsense-rails.css" media="(min-width: 1560px)" />{nl}'
        f"  {HEAD_END}{nl}"
    )


def build_body_block(root_prefix: str, nl: str) -> str:
    return (
        f"  {BODY_START}{nl}"
        f'  <script defer fetchpriority="low" src="{root_prefix}assets/adsense-rails.js" data-root="{root_prefix}"></script>{nl}'
        f"  {BODY_END}{nl}"
    )


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def inject_all() -> int:
    config = load_config()
    client = str(config.get("client", "")).strip()
    if not re.match(r"^ca-pub-\d+$", client):
        print(f"ERROR: Invalid client in {CONFIG_PATH}: {client!r}", file=sys.stderr)
        return 1

    html_files = discover_html_files()
    if len(html_files) != EXPECTED_HTML_COUNT:
        print(
            f"ERROR: Expected {EXPECTED_HTML_COUNT} HTML files, found {len(html_files)}",
            file=sys.stderr,
        )
        return 1

    updated = 0
    for html_path in html_files:
        raw = html_path.read_bytes().decode("utf-8")
        nl = detect_newline(raw)
        root_prefix = compute_root_prefix(html_path)
        head_block = build_head_block(client, root_prefix, nl)
        body_block = build_body_block(root_prefix, nl)

        text = raw
        if HEAD_BLOCK_RE.search(text):
            text = HEAD_BLOCK_RE.sub(head_block, text, count=1)
        else:
            new_text, count = re.subn(
                r"(</head>)",
                lambda m: head_block + m.group(1),
                text,
                count=1,
                flags=re.IGNORECASE,
            )
            if count != 1:
                print(f"ERROR: Missing </head> in {html_path}", file=sys.stderr)
                return 1
            text = new_text

        if BODY_BLOCK_RE.search(text):
            text = BODY_BLOCK_RE.sub(body_block, text, count=1)
        else:
            idx = text.lower().rfind("</body>")
            if idx == -1:
                print(f"ERROR: Missing </body> in {html_path}", file=sys.stderr)
                return 1
            text = text[:idx] + body_block + text[idx:]

        if text != raw:
            html_path.write_bytes(text.encode("utf-8"))
            updated += 1
            print(f"UPDATED: {html_path.relative_to(ROOT).as_posix()} (data-root={root_prefix})")
        else:
            print(f"UNCHANGED: {html_path.relative_to(ROOT).as_posix()} (data-root={root_prefix})")

    print(f"Inject complete: {len(html_files)} checked, {updated} updated.")
    return 0


def verify_all() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not CONFIG_PATH.is_file():
        errors.append(f"Missing config file: {CONFIG_PATH}")
        client = ""
    else:
        try:
            config = load_config()
        except Exception as exc:
            errors.append(f"Invalid JSON in {CONFIG_PATH}: {exc}")
            config = {}

        required_keys = {
            "enabled",
            "client",
            "mode",
            "minViewportWidth",
            "railWidth",
            "railHeight",
            "topOffset",
            "slots",
            "excludePaths",
        }
        missing = sorted(required_keys - set(config.keys()))
        if missing:
            errors.append(f"Config missing keys: {missing}")

        client = str(config.get("client", "")).strip()
        if not re.match(r"^ca-pub-\d+$", client):
            errors.append(f"Invalid AdSense client: {client!r}")

    css_path = ROOT / "assets" / "adsense-rails.css"
    js_path = ROOT / "assets" / "adsense-rails.js"
    if not css_path.is_file():
        errors.append(f"Missing stylesheet: {css_path}")
    if not js_path.is_file():
        errors.append(f"Missing script: {js_path}")

    html_files = discover_html_files()
    if len(html_files) != EXPECTED_HTML_COUNT:
        errors.append(f"Expected {EXPECTED_HTML_COUNT} HTML files, found {len(html_files)}")

    for html_path in html_files:
        rel = html_path.relative_to(ROOT).as_posix()
        root_prefix = compute_root_prefix(html_path)
        text = html_path.read_bytes().decode("utf-8")

        for label, marker in [
            ("HEAD_START", HEAD_START),
            ("HEAD_END", HEAD_END),
            ("BODY_START", BODY_START),
            ("BODY_END", BODY_END),
        ]:
            cnt = text.count(marker)
            if cnt != 1:
                errors.append(f"{rel}: expected 1 {label}, found {cnt}")

        expected_meta = f'<meta name="google-adsense-account" content="{client}" />'
        if client and expected_meta not in text:
            errors.append(f"{rel}: missing meta google-adsense-account ({client})")

        expected_css = (
            f'<link rel="stylesheet" href="{root_prefix}assets/adsense-rails.css" '
            'media="(min-width: 1560px)" />'
        )
        if expected_css not in text:
            errors.append(f"{rel}: missing/mismatched CSS link ({expected_css})")

        expected_js = (
            f'<script defer fetchpriority="low" src="{root_prefix}assets/adsense-rails.js" '
            f'data-root="{root_prefix}"></script>'
        )
        if expected_js not in text:
            errors.append(f"{rel}: missing/mismatched JS tag ({expected_js})")

        resolved_css = (html_path.parent / f"{root_prefix}assets/adsense-rails.css").resolve()
        resolved_js = (html_path.parent / f"{root_prefix}assets/adsense-rails.js").resolve()
        if not resolved_css.is_file():
            errors.append(f"{rel}: resolved CSS does not exist: {resolved_css}")
        if not resolved_js.is_file():
            errors.append(f"{rel}: resolved JS does not exist: {resolved_js}")

        if "adsbygoogle.js" in text:
            errors.append(f"{rel}: contains hardcoded adsbygoogle.js!")

        if "<main" not in text.lower():
            warnings.append(f"{rel}: no <main> tag (will rely on fallback container selector)")

    for w in warnings:
        print(f"WARN: {w}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        print(f"VERIFY FAILED: {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(
        f"VERIFY OK: {len(html_files)}/{EXPECTED_HTML_COUNT} HTML files verified, "
        f"0 hardcoded adsbygoogle.js, client={client}, assets & config valid."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Inject or verify AdSense side rails.")
    parser.add_argument("--verify", action="store_true", help="Verify only, do not modify files.")
    args = parser.parse_args()
    return verify_all() if args.verify else inject_all()


if __name__ == "__main__":
    raise SystemExit(main())
