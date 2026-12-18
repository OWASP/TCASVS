#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate requirement parity between original English TCASVS files and a translation.

Adapted from OWASP ASVS req_check.py (credit: Ata Seren @ataseren) for the
TCASVS 4-column requirement table schema:
    | # | Description | Level | Source |
    | V1.1.1 | Verify that... | 1 | TASVS |

Usage:
    python req_check.py --og <original_file> --tr <translated_file>
"""

from __future__ import annotations

import argparse
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SEPARATOR_CELL_RE = re.compile(r"^:?-{2,}:?$")
REQ_ID_RE = re.compile(r"^V\d+\.\d+\.\d+$")


def extract_table_rows(text: str) -> list[tuple[int, list[str]]]:
    """Extract requirement data rows from Markdown tables as (line_number, columns).

    Skips header rows (where column 0 is '#') and Markdown separator rows.
    """
    rows: list[tuple[int, list[str]]] = []
    in_code_block = False

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not stripped.startswith("|"):
            continue

        # Split pipe-delimited row (handle escaped pipes \| safely)
        placeholder = "\x00PIPE\x00"
        safe_line = stripped.replace(r"\|", placeholder)
        parts = [c.strip().replace(placeholder, r"\|") for c in safe_line.split("|")]
        if parts and parts[0] == "":
            parts = parts[1:]
        if parts and parts[-1] == "":
            parts = parts[:-1]

        if not parts:
            continue
        # Skip separator rows (e.g., |---|---|:---:|---|)
        if all(SEPARATOR_CELL_RE.match(cell) for cell in parts if cell != ""):
            continue
        # Skip table header rows (e.g., | # | Description | Level | Source |)
        if parts[0] == "#":
            continue

        rows.append((line_no, parts))

    return rows


def extract_requirement_rows(text: str) -> list[tuple[int, list[str]]]:
    """Return only table rows whose first column looks like a requirement ID or belongs to a 4-col req table."""
    all_rows = extract_table_rows(text)
    return [row for row in all_rows if len(row[1]) >= 3 and REQ_ID_RE.match(row[1][0])]


def check_req_count(original: str, translation: str) -> bool:
    orig_rows = extract_requirement_rows(original)
    trans_rows = extract_requirement_rows(translation)

    original_reqs = {cols[0] for _, cols in orig_reqs_safe(orig_rows)}
    translation_reqs = {cols[0] for _, cols in orig_reqs_safe(trans_rows)}

    missing_reqs = original_reqs - translation_reqs
    extra_reqs = translation_reqs - original_reqs

    print(f"   Requirements — original: {len(original_reqs)}, translation: {len(translation_reqs)}")

    ok = True
    if missing_reqs:
        print(f"   ❌ Missing requirement IDs in translation ({len(missing_reqs)}):")
        for req in sorted(missing_reqs):
            print(f"      - {req}")
        ok = False

    if extra_reqs:
        print(f"   ❌ Unexpected/extra requirement IDs in translation ({len(extra_reqs)}):")
        for req in sorted(extra_reqs):
            print(f"      - {req}")
        ok = False

    if len(orig_rows) != len(trans_rows):
        print(
            f"   ❌ Duplicate or mismatched requirement row count "
            f"(original rows: {len(orig_rows)}, translation rows: {len(trans_rows)})"
        )
        ok = False

    return ok


def orig_reqs_safe(rows: list[tuple[int, list[str]]]) -> list[tuple[int, list[str]]]:
    return rows


def compare_rows_columns(original: str, translation: str) -> bool:
    orig_rows = extract_requirement_rows(original)
    trans_rows = extract_requirement_rows(translation)

    errors: list[str] = []
    for (o_line, o_cols), (t_line, t_cols) in zip(orig_rows, trans_rows):
        if len(o_cols) != 4 or len(t_cols) != 4:
            errors.append(
                f"Line {t_line} ({o_cols[0]}): expected 4 columns (ID | Description | Level | Source), "
                f"got {len(t_cols)} (check for unescaped '|' in translated text)"
            )
            continue

        # Column 0 (ID), Column 2 (Level), and Column 3 (Source) must match English 1:1
        for col_idx, col_name in ((0, "ID"), (2, "Level"), (3, "Source")):
            if o_cols[col_idx] != t_cols[col_idx]:
                errors.append(
                    f"Line {t_line} ({o_cols[0]}), {col_name} column: "
                    f"expected '{o_cols[col_idx]}', got '{t_cols[col_idx]}'"
                )

        # Column 1 (Description) must be non-empty
        if not t_cols[1].strip():
            errors.append(f"Line {t_line} ({o_cols[0]}): translated Description is empty")

    if errors:
        print("   ❌ Requirement table column mismatches:")
        for err in errors:
            print(f"      - {err}")
        return False

    print("   ✅ All requirement IDs, Levels, and Sources match 1:1")
    return True


def validate_files(og_path: str, tr_path: str) -> bool:
    """Validate requirement presence and non-description column parity."""
    with open(og_path, encoding="utf-8") as f:
        original_text = f.read()
    with open(tr_path, encoding="utf-8") as f:
        translation_text = f.read()

    if not check_req_count(original_text, translation_text):
        return False

    if not compare_rows_columns(original_text, translation_text):
        return False

    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate that all TCASVS requirements exist accurately in a translated chapter file"
    )
    parser.add_argument("--og", required=True, help="Path to original English TCASVS file")
    parser.add_argument("--tr", required=True, help="Path to translated TCASVS file")
    args = parser.parse_args()

    ok = validate_files(args.og, args.tr)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
