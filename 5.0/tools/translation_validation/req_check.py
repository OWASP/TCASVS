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

SEPARATOR_CELL_RE = re.compile(r"^:?-{1,}:?$")
REQ_ID_RE = re.compile(r"^V\d+\.\d+\.\d+$")


def _split_pipe_row(stripped: str) -> list[str]:
    """Split a pipe-delimited Markdown table row while preserving escaped pipes (\\|)."""
    placeholder = "\x00PIPE\x00"
    safe_line = stripped.replace(r"\|", placeholder)
    parts = [c.strip().replace(placeholder, r"\|") for c in safe_line.split("|")]
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    return parts


def _is_separator_row(parts: list[str]) -> bool:
    return bool(parts) and all(SEPARATOR_CELL_RE.match(cell) is not None for cell in parts)


def extract_tables(text: str) -> list[list[tuple[int, list[str]]]]:
    """Extract contiguous Markdown pipe tables outside fenced code blocks."""
    tables: list[list[tuple[int, list[str]]]] = []
    current_table: list[tuple[int, list[str]]] = []
    in_code_block = False

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            if current_table:
                tables.append(current_table)
                current_table = []
            in_code_block = not in_code_block
            continue

        if not in_code_block and stripped.startswith("|"):
            parts = _split_pipe_row(stripped)
            if parts:
                current_table.append((line_no, parts))
                continue

        if current_table:
            tables.append(current_table)
            current_table = []

    if current_table:
        tables.append(current_table)

    return tables


def check_table_structure(original: str, translation: str) -> bool:
    """Verify every chapter table has a valid 4-column header, 4-column separator, and valid req IDs."""
    orig_tables = extract_tables(original)
    trans_tables = extract_tables(translation)
    errors: list[str] = []

    if len(orig_tables) != len(trans_tables):
        errors.append(
            f"Markdown table count mismatch: English has {len(orig_tables)} tables, "
            f"translation has {len(trans_tables)}"
        )

    for idx, t_table in enumerate(trans_tables, start=1):
        if len(t_table) < 3:
            first_line = t_table[0][0] if t_table else "?"
            errors.append(
                f"Table #{idx} (line {first_line}): expected header + separator + requirement rows, "
                f"got only {len(t_table)} row(s)"
            )
            continue

        h_line, h_cols = t_table[0]
        s_line, s_cols = t_table[1]

        if len(h_cols) != 4 or any(c == "" for c in h_cols):
            errors.append(
                f"Line {h_line}: table header must have 4 non-empty columns "
                f"(ID | Description | Level | Source), got {len(h_cols)}"
            )

        if len(s_cols) != 4 or not _is_separator_row(s_cols):
            errors.append(
                f"Line {s_line}: table separator row must have 4 valid Markdown alignment cells "
                f"(e.g., |---|---|:---:|---|), got {len(s_cols)} column(s)"
            )

        for r_line, r_cols in t_table[2:]:
            if not r_cols or not REQ_ID_RE.match(r_cols[0]):
                got_id = r_cols[0] if r_cols else ""
                errors.append(
                    f"Line {r_line}: invalid requirement ID '{got_id}' in column 1 "
                    "(expected pattern V<ch>.<sec>.<item>)"
                )

    if errors:
        print("   ❌ Requirement table structural errors:")
        for err in errors:
            print(f"      - {err}")
        return False

    return True


def extract_table_rows(text: str) -> list[tuple[int, list[str]]]:
    """Extract requirement data rows from Markdown tables as (line_number, columns)."""
    rows: list[tuple[int, list[str]]] = []
    for table in extract_tables(text):
        for idx, (line_no, parts) in enumerate(table):
            if idx == 0 and (parts[0] == "#" or (len(table) > 1 and _is_separator_row(table[1][1]))):
                continue
            if _is_separator_row(parts):
                continue
            rows.append((line_no, parts))
    return rows


def extract_requirement_rows(text: str) -> list[tuple[int, list[str]]]:
    """Return requirement rows whose first column matches V<ch>.<sec>.<item>."""
    all_rows = extract_table_rows(text)
    return [row for row in all_rows if row[1] and REQ_ID_RE.match(row[1][0])]


def check_req_count(original: str, translation: str) -> bool:
    orig_rows = extract_requirement_rows(original)
    trans_rows = extract_requirement_rows(translation)

    original_reqs = {cols[0] for _, cols in orig_rows}
    translation_reqs = {cols[0] for _, cols in trans_rows}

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
    """Validate table structure, requirement presence, and non-description column parity."""
    with open(og_path, encoding="utf-8") as f:
        original_text = f.read()
    with open(tr_path, encoding="utf-8") as f:
        translation_text = f.read()

    tables_ok = check_table_structure(original_text, translation_text)
    counts_ok = check_req_count(original_text, translation_text)
    if not counts_ok:
        return False

    cols_ok = compare_rows_columns(original_text, translation_text)
    return tables_ok and cols_ok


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
