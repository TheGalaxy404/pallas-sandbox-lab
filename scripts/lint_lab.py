"""Strict zero-PII, zero-personal, zero-cognitive, zero-Module-4 linter for pallas-sandbox-lab.

Zero third-party dependencies. Runs locally and in GitHub Actions CI.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

REQUIRED_VOLUMES = (
    "volumes/01_silicon_and_thermal_physics.md",
    "volumes/02_tactical_sandboxes_and_inversions.md",
    "volumes/03_11d_cosmology_and_info_physics.md",
    "volumes/04_the_friction_paradox.md",
    "volumes/05_grounded_ai_architectures_and_self_training.md",
    "volumes/06_lucky_guesses_and_spinoffs.md",
    "volumes/07_the_review_bus_chronicles.md",
    "volumes/08_elastic_memory_graphs_and_agentic_security.md",
    "volumes/09_review_bus_chronicles_season_2.md",
    "volumes/10_macroeconomic_liquidity_physics.md",
    "volumes/11_the_anti_survivorship_ledger.md",
)
REQUIRED_COVERS = (
    "covers/01_Cover_Silicon_And_Thermal_Physics.jpg",
    "covers/02_Cover_Tactical_Sandboxes_And_Inversions.jpg",
    "covers/03_Cover_11D_Cosmology_And_Info_Physics.jpg",
    "covers/04_Cover_The_Friction_Paradox.jpg",
    "covers/05_Cover_Grounded_AI_And_Self_Training.jpg",
    "covers/06_Cover_Lucky_Guesses_And_Spinoffs.jpg",
    "covers/07_Cover_The_Review_Bus_Chronicles.jpg",
    "covers/08_Cover_Elastic_Memory_Graphs_And_Agentic_Security.jpg",
    "covers/09_Cover_Review_Bus_Chronicles_Season_2.jpg",
    "covers/10_Cover_Macroeconomic_Liquidity_Physics.jpg",
    "covers/11_Cover_The_Anti_Survivorship_Ledger.jpg",
)
REQUIRED_ASSETS = (
    "assets/11d_concentric_flow.jpg",
    "assets/11d_manifold_eversion.jpg",
    "assets/11d_cosmology_master.jpg",
)
REQUIRED_SPRITES = (
    "assets/sprites/null.png",
    "assets/sprites/void.png",
    "assets/sprites/pointer.png",
    "assets/sprites/mg_c.png",
    "assets/sprites/dag_n.png",
    "assets/sprites/dag_o.png",
    "assets/sprites/dag_c.png",
    "assets/sprites/oom_gremlin.png",
)

FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("file_uri", re.compile("file:" + "///", re.I)),
    ("windows_drive_path", re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:\\")),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("uk_mobile", re.compile(r"(?<!\d)(?:\+44[\s_-]?7|07)\d{3}[\s_-]?\d{6}\b")),
    ("uk_reg_plate", re.compile(r"\b(?!(?:fp|bf|tf)(?:16|32|64)\b)[A-HJ-PR-Y]{2}\d{2}[\s_-]?[A-HJ-PR-Z]{3}\b", re.I)),
    ("uk_postcode", re.compile(r"\b(?:[A-Z]{1,2}\d[A-Z\d]?[\s_-]?\d[ABD-HJLNP-UW-Z]{2})\b", re.I)),
    ("uk_ni_number", re.compile(r"\b[A-CEGHJ-PR-TW-Z]{2}[\s_-]?\d{2}[\s_-]?\d{2}[\s_-]?\d{2}[\s_-]?[A-D]\b", re.I)),
    ("api_key", re.compile(r"(?:AIza[0-9A-Za-z_-]{35}|\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b)")),
    ("module4_ref", re.compile(r"\bModule\s*4\b|04_CENTAUR", re.I)),
    ("internal_archive_ref", re.compile(r"\bL\d{4,6}\b|Screenshot_2026|\.dotx\b|\.docx\b", re.I)),
    ("personal_cognitive_or_bio", re.compile(r"\bADHD\b|autis|neurodiverg|neurotyp|psychometric|\bIQ\b|dual-battery|Mental\s+DLSS|4D\s+visuospatial|thermal\s+checkerboard|visual\s+arts|academic\s+credentials|10-hour\s+offline|smart\s?watch|welfare\s+checksum|sleep\s+deprivation|childhood\s+scenes|amygdala\s+anxiety|sugar\s+crav", re.I)),
    ("internal_node_acronyms", re.compile(r"\b(?:MG|LAG|DAG)\b")),
    ("external_shields_badge", re.compile(r"img\.shields\.io", re.I)),
    ("dangling_bold_marker", re.compile(r"^\*\*$", re.M)),
    ("broken_gfm_math", re.compile(r"\[[^\]\n]*\$(?!`)[^\]\n]*\]|\bsub-\$(?!`)|(?<!\$)`[^`\n]*\\(?:text\{|times\b|approx\b|sim\b|frac\b|sqrt\b|cdot\b|pm\b|odot\b|hbar\b|ell\b|implies\b)[^`\n]*`(?!\$)|\\text\{--\}")),
)


def _iter_json_strings(obj: object):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                yield k
            yield from _iter_json_strings(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_json_strings(item)


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED_VOLUMES + REQUIRED_COVERS + REQUIRED_ASSETS + REQUIRED_SPRITES:
        if not (ROOT_DIR / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    skip_dirs = {".git", "__pycache__", ".venv", "dist"}
    for path in sorted(ROOT_DIR.rglob("*")):
        rel_path = path.relative_to(ROOT_DIR)
        if any(part in skip_dirs for part in rel_path.parts) or not path.is_file():
            continue
        rel = rel_path.as_posix()
        if path.suffix.lower() == ".tmp":
            errors.append(f"Stray temporary file: {rel}")
            continue
        if path.suffix.lower() not in {".md", ".py", ".yml", ".yaml", ".txt", ".json"} and path.name not in (".gitignore", "LICENSE"):
            continue
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel}: contains UTF-8 BOM")
        if rel == "scripts/lint_lab.py":
            continue
        text = raw.decode("utf-8", errors="replace")
        matched_labels: set[str] = set()
        for label, pat in FORBIDDEN_PATTERNS:
            if label == "internal_node_acronyms" and rel in {
                "volumes/07_the_review_bus_chronicles.md",
                "volumes/09_review_bus_chronicles_season_2.md",
                "README.md",
                "scripts/build_books.py",
            }:
                continue
            for m in pat.finditer(text):
                line_no = text.count("\n", 0, m.start()) + 1
                errors.append(f"{rel}:L{line_no} matched forbidden rule '{label}': {m.group(0)!r}")
                matched_labels.add(label)
        if path.suffix.lower() == ".json":
            try:
                parsed = json.loads(text)
            except Exception:
                parsed = None
            if parsed is not None:
                for val in _iter_json_strings(parsed):
                    for label, pat in FORBIDDEN_PATTERNS:
                        if label not in matched_labels and pat.search(val):
                            errors.append(f"{rel}:json_decoded matched forbidden rule '{label}'")
                            matched_labels.add(label)

    if errors:
        print(f"LAB LINT FAILED ({len(errors)} issue(s)):")
        for e in errors[:60]:
            print(f" - {e}")
        return 1

    print("LAB LINT PASSED: 11/11 sanitized volumes, 11/11 covers, 3/3 11D assets, 8/8 sprites, 0 PII/workplace/cognitive/Module-4/archive hits.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
