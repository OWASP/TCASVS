#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate structural parity between an original English TCASVS file and a translation.

Adapted from OWASP ASVS structural_check.py (credit: Ata Seren @ataseren).
Checks:
1. Blank-line positions match the original English file.
2. Markdown heading count, levels (# / ## / ###), and V-chapter/section ordinals match.
3. Fenced code block delimiters (```) are balanced and match in count.

Usage:
    python structural_check.py --original <original_file> --translated <translated_file>
"""

from __future__ import annotations

import argparse
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
CHAPTER_ORD_RE = re.compile(r"^V(\d+)\b")
SECTION_ORD_RE = re.compile(r"^V(\d+\.\d+)\b")


def extract_newlines(text: str) -> list[int]:
    """Return 1-based line numbers of blank lines."""
    return [i for i, line in enumerate(text.splitlines(), start=1) if line.strip() == ""]


def check_newlines(orig: list[int], trans: list[int]) -> tuple[bool, str | None, int, int]:
    """Compare blank-line positions and return mismatch details if any."""
    min_len = min(len(orig), len(trans))
    for idx in range(min_len):
        if orig[idx] != trans[idx]:
            return (
                False,
                f"Mismatch at blank line #{idx + 1}: English at line {orig[idx]}, translation at line {trans[idx]}",
                len(orig),
                len(trans),
            )
    if len(orig) != len(trans):
        return (
            False,
            f"Blank-line count differs starting at blank line #{min_len + 1}",
            len(orig),
            len(trans),
        )
    return True, None, len(orig), len(trans)


def extract_headings_and_fences(text: str) -> tuple[list[tuple[int, str, str]], int]:
    """Extract (line_no, hashes, title) outside code fences, plus fence delimiter count."""
    headings: list[tuple[int, str, str]] = []
    fence_count = 0
    in_code_block = False

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            fence_count += 1
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
        m = HEADING_RE.match(stripped)
        if m:
            headings.append((line_no, m.group(1), m.group(2).strip()))

    return headings, fence_count


def check_headings_and_fences(original_text: str, translation_text: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    o_headings, o_fences = extract_headings_and_fences(original_text)
    t_headings, t_fences = extract_headings_and_fences(translation_text)

    if t_fences % 2 != 0:
        errors.append(f"Unclosed code fence in translation (found {t_fences} '```' lines)")
    elif o_fences != t_fences:
        errors.append(f"Code fence count mismatch: English has {o_fences}, translation has {t_fences}")

    if len(o_headings) != len(t_headings):
        errors.append(
            f"Heading count mismatch: English has {len(o_headings)} headings, translation has {len(t_headings)}"
        )
        return False, errors

    for (o_line, o_hashes, o_title), (t_line, t_hashes, t_title) in zip(o_headings, t_headings):
        if o_hashes != t_hashes:
            errors.append(
                f"Heading level mismatch at line {t_line}: expected '{o_hashes}' (matching English line {o_line}), got '{t_hashes}'"
            )

        # Preserve V{n} and V{n}.{m} prefixes on chapter/section headings
        sec_m = SECTION_ORD_RE.match(o_title)
        ch_m = CHAPTER_ORD_RE.match(o_title)
        if sec_m:
            expected_prefix = f"V{sec_m.group(1)}"
            if not t_title.startswith(expected_prefix + " "):
                errors.append(
                    f"Section heading at line {t_line} must start with '{expected_prefix} ' (got '{t_title}')"
                )
        elif ch_m:
            expected_prefix = f"V{ch_m.group(1)}"
            if not t_title.startswith(expected_prefix + " "):
                errors.append(
                    f"Chapter heading at line {t_line} must start with '{expected_prefix} ' (got '{t_title}')"
                )

    return len(errors) == 0, errors


def validate_files(og_path: str, tr_path: str) -> bool:
    with open(og_path, encoding="utf-8") as f:
        original_text = f.read()
    with open(tr_path, encoding="utf-8") as f:
        translation_text = f.read()

    headings_ok, heading_errors = check_headings_and_fences(original_text, translation_text)
    if not headings_ok:
        for err in heading_errors:
            print(f"   ❌ {err}")

    orig_newlines = extract_newlines(original_text)
    trans_newlines = extract_newlines(translation_text)
    nl_ok, msg, o_count, t_count = check_newlines(orig_newlines, trans_newlines)

    if not nl_ok:
        print(f"   ❌ Blank-line mismatch (English: {o_count}, translation: {t_count}): {msg}")
        return False

    if not headings_ok:
        return False

    print(f"   ✅ Structure & headings match (blank lines={o_count}, headings={len(extract_headings_and_fences(original_text)[0])})")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate that a translated TCASVS file preserves original Markdown structure"
    )
    parser.add_argument("--original", "-o", dest="original", required=True, help="Path to original English TCASVS file")
    parser.add_argument("--translated", "-t", dest="translated", required=True, help="Path to translated TCASVS file")
    args = parser.parse_args()

    ok = validate_files(args.original, args.translated)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
