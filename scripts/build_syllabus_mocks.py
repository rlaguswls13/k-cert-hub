#!/usr/bin/env python3
"""
Build the 24 official-syllabus mock/expected question banks (`bank_type: "syllabus_mock"`),
preserve all 221 real past-exam certs (`217` bank JSONs + `4` flagships),
and rebuild unified outputs to achieve 245 / 245 (100%) Live National Certifications:
  - data/national_banks/*.json
  - data/national_banks/manifest.json
  - data/national_banks/search_index.json (compact v2)
  - data/national_exams.db
  - data/national_certs.json
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import supplement_missing_national
from syllabus_mocks import ALL_MOCK_BANKS

ROOT = SCRIPTS_DIR.parent
CATALOG_PATH = ROOT / "data" / "national_certs.json"
BANKS_DIR = ROOT / "data" / "national_banks"
MANIFEST_PATH = BANKS_DIR / "manifest.json"
SEARCH_INDEX_PATH = BANKS_DIR / "search_index.json"
DB_PATH = ROOT / "data" / "national_exams.db"
FLAGSHIP_IDS = {"itpe", "eip", "isec", "bda"}

SUBSCRIPT_MAP = str.maketrans("0123456789+-", "₀₁₂₃₄₅₆₇₈₉₊₋")
SUPERSCRIPT_MAP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")


def clean_math_to_unicode(text: str) -> str:
    """Convert inline LaTeX markers into clean textbook Unicode for plain-text rendering."""
    if "$" not in text and "\\" not in text:
        return text

    def _conv_frac(m: re.Match) -> str:
        return f"({m.group(1)})/({m.group(2)})"

    s = text
    s = re.sub(r"\\text\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\mathbf\{([^{}]+)\}", r"\1", s)
    repls = [
        (r"\%", "%"),
        (r"\;", " "),
        (r"\,", " "),
        (r"\circ", "°"),
        (r"\mu", "μ"),
        (r"\approx", "≈"),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\times", "×"),
        (r"\cdot", "·"),
        (r"\infty", "∞"),
        (r"\to", "→"),
        (r"\pm", "±"),
        (r"\propto", "∝"),
        (r"\sim", "~"),
        (r"\theta", "θ"),
        (r"\Delta", "Δ"),
        (r"\phi", "φ"),
        (r"\omega", "ω"),
        (r"\zeta", "ζ"),
        (r"\sigma", "σ"),
        (r"\alpha", "α"),
        (r"\beta", "β"),
        (r"\varepsilon", "ε"),
        (r"\rho", "ρ"),
        (r"\kappa", "κ"),
        (r"\Omega", "Ω"),
        (r"\bar{X}", "X̄"),
        (r"\overline{Q_n}", "Q̄ₙ"),
        (r"\max", "max"),
        (r"\det", "det"),
        (r"\ln", "ln"),
        (r"\sin", "sin"),
    ]
    for pat, rep in repls:
        s = s.replace(pat, rep)
    s = re.sub(r"\\overline\{([^{}]+)\}", r"¬(\1)", s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    for _ in range(2):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", _conv_frac, s)
    s = s.replace("^{2}", "²").replace("^2", "²").replace("^{3}", "³").replace("^3", "³")
    s = s.replace("°C", "℃").replace("^°C", "℃").replace("^°", "°")
    s = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", s)
    s = s.replace("$", "")
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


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

    # 1. Load existing real past-exam banks (MUST NOT overwrite any past_exam bank!)
    banks_by_id: dict[str, dict] = {}
    for p in sorted(BANKS_DIR.glob("*.json")):
        if p.name in ("manifest.json", "search_index.json"):
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        cid = data["meta"]["cert_id"]
        bt = data["meta"].get("bank_type", "past_exam")
        if bt == "past_exam":
            banks_by_id[cid] = {
                "cert": data["cert"],
                "bank_type": "past_exam",
                "question_mode": data["meta"]["question_mode"],
                "source_label": data["meta"]["source_label"],
                "rounds": data["meta"]["rounds"],
                "questions": data["questions"],
            }

    existing_real = len(banks_by_id) + len(FLAGSHIP_IDS)
    expected_mock_ids = sorted(cid for cid in all_certs if cid not in banks_by_id and cid not in FLAGSHIP_IDS)
    provided_mock_ids = sorted(ALL_MOCK_BANKS.keys())
    assert expected_mock_ids == provided_mock_ids, (
        f"Mock cert mismatch!\n  expected={expected_mock_ids}\n  provided={provided_mock_ids}"
    )

    # 2. Validate, normalize, deterministically shuffle mcq4 choices, and insert syllabus mocks
    ans_dist = {1: 0, 2: 0, 3: 0, 4: 0}
    total_mock_qs = 0

    for cid in expected_mock_ids:
        cert_meta = all_certs[cid]
        spec = ALL_MOCK_BANKS[cid]
        mode = spec["question_mode"]
        basis = spec["syllabus_basis"]
        raw_qs = spec["questions"]
        assert len(raw_qs) >= 20, f"{cid}: expected >= 20 questions, got {len(raw_qs)}"

        seen_stems: set[str] = set()
        built_qs: list[dict] = []
        rounds_seen: list[str] = []

        for idx, rq in enumerate(raw_qs, start=1):
            stem = clean_math_to_unicode(rq["stem"])
            expl = clean_math_to_unicode(rq["explanation"])
            assert len(stem) >= 8, f"{cid} q{idx}: stem too short"
            assert stem not in seen_stems, f"{cid} q{idx}: duplicate stem"
            seen_stems.add(stem)
            assert expl and len(expl) >= 12, f"{cid} q{idx}: missing explanation"
            assert "<img" not in stem.lower() and "<svg" not in stem.lower(), f"{cid} q{idx}: visual tag"

            rlabel = rq["round_label"]
            if rlabel not in rounds_seen:
                rounds_seen.append(rlabel)

            if mode == "mcq4":
                opts = [clean_math_to_unicode(o) for o in rq["options"]]
                assert len(opts) == 4 and len(set(opts)) == 4 and all(len(o) >= 1 for o in opts), (
                    f"{cid} q{idx}: invalid/duplicate options: {opts}"
                )
                ans = int(rq["answer"])
                assert ans in (1, 2, 3, 4), f"{cid} q{idx}: bad answer {ans}"

                # Deterministically shuffle options so answers spread evenly across ①②③④
                correct_opt = opts[ans - 1]
                rng = random.Random(f"kcert-v27-{cid}-{idx}")
                rng.shuffle(opts)
                new_ans = opts.index(correct_opt) + 1
                ans_dist[new_ans] += 1

                built_qs.append(
                    {
                        "qid": f"{cid}-mock-q{idx}",
                        "round_id": 1,
                        "round_label": rlabel,
                        "stage": "필기",
                        "period": "출제기준 모의",
                        "q_no": idx,
                        "question_type": "mcq4",
                        "stem": stem,
                        "options": opts,
                        "answer": new_ans,
                        "accuracy": None,
                        "source": f"공식 출제기준 핵심 모의 ({cert_meta['name']})",
                        "explanation": expl,
                    }
                )
            else:
                assert mode == "essay", f"{cid}: unknown mode {mode}"
                period = rq["period"]
                built_qs.append(
                    {
                        "qid": f"{cid}-mock-q{idx}",
                        "round_id": 1,
                        "round_label": rlabel,
                        "stage": "필기",
                        "period": period,
                        "q_no": idx,
                        "question_type": "essay",
                        "stem": stem,
                        "options": [],
                        "answer": None,
                        "accuracy": None,
                        "source": f"공식 출제기준 예상 ({cert_meta['name']} · {period})",
                        "explanation": expl,
                    }
                )

        total_mock_qs += len(built_qs)
        banks_by_id[cid] = {
            "cert": cert_meta,
            "bank_type": "syllabus_mock",
            "question_mode": mode,
            "source_label": f"📘 공식 출제기준 핵심 모의/예상 ({basis})",
            "rounds": rounds_seen,
            "questions": built_qs,
        }

    print(
        f"Prepared {len(expected_mock_ids)} syllabus_mock banks ({total_mock_qs} Qs). "
        f"Answer distribution across ①②③④: {ans_dist}"
    )
    print(f"Rebuilding unified outputs ({existing_real} real past_exam + {len(expected_mock_ids)} syllabus_mock = {len(banks_by_id) + len(FLAGSHIP_IDS)} total)...")
    supplement_missing_national.rebuild_unified_outputs(banks_by_id)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    print("\n=== v2.7.0 BUILD COMPLETE ===")
    print(f"Total Live National Certs: {manifest['meta']['total_certs']} / {len(all_certs)}")
    print(f"By Bank Type: {manifest['meta'].get('by_bank_type')}")
    print(f"Total Questions (manifest/DB): {manifest['meta']['total_questions']}")
    print(f"By Grade Certs: {manifest['meta']['by_grade_certs']}")
    print(f"search_index.json size: {SEARCH_INDEX_PATH.stat().st_size // 1024} KB")
    print(f"national_exams.db size: {DB_PATH.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
