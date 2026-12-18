#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Driver script to validate TCASVS translations against 5.0/en/.

Adapted from OWASP ASVS validate_translation.py.
Verifies:
- BCP-47 lowercase directory naming (e.g., 'fr-ca', 'es', 'pt-br', 'zh-cn')
- Presence and required keys of 0x00-Header.yaml
- 1:1 file completeness against 5.0/en/0x*.md (no missing or unexpected files)
- Requirement ID, Level, and Source parity across all chapter files (req_check)
- Heading, code-fence, and blank-line structural parity across all Markdown files (structural_check)
- End-to-end TCASVS parser parity (chapters, sections, and total requirement counts match 5.0/en/)

Usage:
    python 5.0/tools/translation_validation/validate_translation.py --translated-folder fr-ca
    python 5.0/tools/translation_validation/validate_translation.py --all
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

_THIS_DIR = Path(__file__).resolve().parent
_TOOLS_DIR = _THIS_DIR.parent
for p in (str(_THIS_DIR), str(_TOOLS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import req_check as req_validator  # type: ignore
import structural_check as struct_validator  # type: ignore
from tcasvs import TCASVS  # type: ignore

LOCALE_SLUG_RE = re.compile(r"^[a-z]{2}(?:-[a-z]{2})?$")
CHAPTER_FILE_RE = re.compile(r"^0x1\d-V\d+-.*\.md$")
REQUIRED_HEADER_KEYS = ("title:", "subtitle:", "date:", "titlepage:")


def validate_header_yaml(header_path: Path) -> bool:
    if not header_path.is_file():
        print(f"❌ Missing metadata file: {header_path.name}")
        return False

    content = header_path.read_text(encoding="utf-8")
    missing_keys = [
        key for key in REQUIRED_HEADER_KEYS if not re.search(rf"^\s*{re.escape(key)}", content, re.MULTILINE)
    ]
    if missing_keys:
        print(f"❌ {header_path.name} is missing required keys: {', '.join(missing_keys)}")
        return False

    print(f"✅ {header_path.name} — metadata keys valid")
    return True


def validate_locale(base_50_dir: Path, locale: str) -> bool:
    print(f"\n==========================================")
    print(f"Validating TCASVS translation: '{locale}'")
    print(f"==========================================")

    if not LOCALE_SLUG_RE.match(locale):
        print(
            f"❌ Invalid locale folder name '{locale}'. "
            "Use lowercase ISO 639-1 or BCP-47 hyphenated codes (e.g., 'fr-ca', 'es', 'pt-br', 'zh-cn')."
        )
        return False

    original_dir = base_50_dir / "en"
    translated_dir = base_50_dir / locale

    if not original_dir.is_dir():
        print(f"❌ Original English directory not found: {original_dir}")
        return False

    if not translated_dir.is_dir():
        print(f"❌ Translated directory not found: {translated_dir}")
        return False

    header_ok = validate_header_yaml(translated_dir / "0x00-Header.yaml")

    md_files = sorted(original_dir.glob("0x*.md"))
    extra_md = sorted(
        f.name for f in translated_dir.glob("0x*.md") if not (original_dir / f.name).is_file()
    )
    if extra_md:
        print(f"❌ Unexpected Markdown files in {locale}/ not present in en/: {', '.join(extra_md)}")

    results = []
    for original_file in md_files:
        fname = original_file.name
        translated_file = translated_dir / fname

        if not translated_file.is_file():
            print(f"❌ Missing translation for {fname}")
            results.append({"file": fname, "missing": True, "req": None, "struct": None})
            continue

        print(f"🔍 Validating {fname} ...")
        if CHAPTER_FILE_RE.match(fname):
            req_status: object = req_validator.validate_files(str(original_file), str(translated_file))
        else:
            req_status = "skipped"

        struct_status = struct_validator.validate_files(str(original_file), str(translated_file))
        results.append(
            {
                "file": fname,
                "missing": False,
                "req": req_status,
                "struct": struct_status,
            }
        )

    # End-to-end parser parity check against 5.0/en/
    parser_ok = True
    missing_count = sum(1 for r in results if r["missing"])
    if missing_count == 0:
        en_model = TCASVS(str(original_dir))
        tr_model = TCASVS(str(translated_dir))
        en_chapters = len(en_model.standard["Requirements"])
        tr_chapters = len(tr_model.standard["Requirements"])
        en_sections = sum(len(ch["Items"]) for ch in en_model.standard["Requirements"])
        tr_sections = sum(len(ch["Items"]) for ch in tr_model.standard["Requirements"])
        en_reqs = len(en_model.flat_requirements)
        tr_reqs = len(tr_model.flat_requirements)

        if (en_chapters, en_sections, en_reqs) != (tr_chapters, tr_sections, tr_reqs):
            print(
                f"❌ Parser parity mismatch: en=({en_chapters} chapters, {en_sections} sections, {en_reqs} reqs) "
                f"vs {locale}=({tr_chapters} chapters, {tr_sections} sections, {tr_reqs} reqs)"
            )
            parser_ok = False
        elif not tr_model.standard.get("Version"):
            print("❌ Parser failed to extract Version from Frontispiece")
            parser_ok = False
        else:
            print(
                f"✅ Parser parity OK: {tr_chapters} chapters, {tr_sections} sections, "
                f"{tr_reqs} requirements (v{tr_model.standard['Version']})"
            )
    else:
        parser_ok = False

    print("\n----- Per-file summary -----")
    for r in results:
        if r["missing"]:
            print(f"❌ {r['file']} — missing translation")
            continue
        req_txt = "ok" if r["req"] is True else ("skipped" if r["req"] == "skipped" else "fail")
        struct_txt = "ok" if r["struct"] is True else "fail"
        passed = ((r["req"] is True) or (r["req"] == "skipped")) and (r["struct"] is True)
        prefix = "✅" if passed else "❌"
        print(f"{prefix} {r['file']} — req: {req_txt}, struct: {struct_txt}")

    total = len(md_files)
    req_failures = sum(1 for r in results if (not r["missing"]) and (r["req"] is False))
    struct_failures = sum(1 for r in results if (not r["missing"]) and (r["struct"] is False))
    overall_ok = (
        header_ok
        and not extra_md
        and missing_count == 0
        and req_failures == 0
        and struct_failures == 0
        and parser_ok
    )

    print("\n----- Summary -----")
    print(f"Total Markdown files: {total}")
    print(f"{'✅' if missing_count == 0 else '❌'} Missing files: {missing_count}")
    print(f"{'✅' if req_failures == 0 else '❌'} Requirement check failures: {req_failures}")
    print(f"{'✅' if struct_failures == 0 else '❌'} Structural check failures: {struct_failures}")
    print(f"{'✅' if parser_ok else '❌'} End-to-end parser check: {'PASS' if parser_ok else 'FAIL'}")
    print(f"{'✅' if overall_ok else '❌'} Overall ({locale}): {'PASS' if overall_ok else 'FAIL'}")

    return overall_ok


def discover_locales(base_50_dir: Path) -> list[str]:
    excluded = {"en", "build", "dist", "images", "mappings", "templates", "tools"}
    locales = []
    for child in sorted(base_50_dir.iterdir()):
        if not child.is_dir() or child.name in excluded or child.name.startswith("docs_"):
            continue
        locales.append(child.name)
    return locales


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate TCASVS translations against 5.0/en/")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--translated-folder",
        help="Locale folder inside 5.0/ to validate (e.g., 'fr-ca', 'es', 'pt-br')",
    )
    group.add_argument(
        "--all",
        action="store_true",
        help="Auto-discover and validate all non-English locale directories under 5.0/",
    )
    args = parser.parse_args()

    base_50_dir = Path(__file__).resolve().parents[2]

    if args.all:
        locales = discover_locales(base_50_dir)
        if not locales:
            print("ℹ️ No non-English translation directories found under 5.0/. Nothing to validate.")
            return 0
        all_passed = True
        for loc in locales:
            if not validate_locale(base_50_dir, loc):
                all_passed = False
        return 0 if all_passed else 1

    return 0 if validate_locale(base_50_dir, args.translated_folder) else 1


if __name__ == "__main__":
    raise SystemExit(main())
