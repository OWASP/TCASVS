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
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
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
from cyclonedx import CycloneDX  # type: ignore
from tcasvs import TCASVS  # type: ignore

LOCALE_SLUG_RE = re.compile(r"^[a-z]{2}(?:-[a-z]{2})?$")
CHAPTER_FILE_RE = re.compile(r"^0x1\d-V\d+-.*\.md$")
YAML_KV_RE = re.compile(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$")
UNESCAPED_INNER_DQUOTE_RE = re.compile(r'(?<!\\)"')


def _parse_yaml_scalar(key: str, raw_val: str, line_no: int) -> tuple[str, str | None]:
    """Parse and validate YAML scalar quoting on a single line without requiring PyYAML."""
    if raw_val.startswith('"'):
        if len(raw_val) < 2 or not raw_val.endswith('"') or raw_val.endswith(r'\"'):
            return "", f"Line {line_no} ({key}): unclosed double-quoted YAML string"
        inner = raw_val[1:-1]
        if UNESCAPED_INNER_DQUOTE_RE.search(inner):
            return "", f"Line {line_no} ({key}): unescaped inner '\"' inside double-quoted YAML string"
        return inner.replace(r'\"', '"').replace(r"\\", "\\"), None

    if raw_val.startswith("'"):
        if len(raw_val) < 2 or not raw_val.endswith("'"):
            return "", f"Line {line_no} ({key}): unclosed single-quoted YAML string"
        inner = raw_val[1:-1].replace("''", "")
        if "'" in inner:
            return "", f"Line {line_no} ({key}): unescaped inner \"'\" inside single-quoted YAML string (use '' to escape)"
        return raw_val[1:-1].replace("''", "'"), None

    return raw_val, None


def _parse_header_yaml_lines(header_path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    parsed: dict[str, str] = {}
    lines = header_path.read_text(encoding="utf-8").splitlines()
    non_empty = [(idx, ln) for idx, ln in enumerate(lines, start=1) if ln.strip() != ""]

    if len(non_empty) < 3 or non_empty[0][1].strip() != "---" or non_empty[-1][1].strip() != "---":
        errors.append("File must start and end with '---' YAML frontmatter delimiters")
        return parsed, errors

    for line_no, raw_line in non_empty[1:-1]:
        stripped = raw_line.strip()
        if stripped.startswith("#"):
            continue
        m = YAML_KV_RE.match(raw_line)
        if not m:
            errors.append(f"Line {line_no}: invalid YAML entry '{stripped}'")
            continue
        key, raw_val = m.group(1), m.group(2)
        scalar_val, quote_err = _parse_yaml_scalar(key, raw_val, line_no)
        if quote_err is not None:
            errors.append(quote_err)
            continue
        parsed[key] = scalar_val

    if not errors and importlib.util.find_spec("yaml") is not None:
        import yaml  # type: ignore

        body = "\n".join(ln for _, ln in non_empty[1:-1])
        try:
            loaded = yaml.safe_load(body)
            if not isinstance(loaded, dict):
                errors.append("YAML frontmatter did not parse as a mapping")
        except Exception as exc:
            errors.append(f"YAML parse error: {exc}")

    return parsed, errors


def validate_header_yaml(en_header_path: Path, header_path: Path, base_50_dir: Path) -> bool:
    if not header_path.is_file():
        print(f"❌ Missing metadata file: {header_path.name}")
        return False

    en_keys, _ = _parse_header_yaml_lines(en_header_path)
    tr_keys, parse_errors = _parse_header_yaml_lines(header_path)

    if parse_errors:
        print(f"❌ {header_path.name} has YAML syntax errors:")
        for err in parse_errors:
            print(f"   - {err}")
        return False

    missing_keys = [k for k in en_keys if k not in tr_keys]
    if missing_keys:
        print(f"❌ {header_path.name} is missing required keys from en/0x00-Header.yaml: {', '.join(missing_keys)}")
        return False

    if "lang" in tr_keys:
        print(
            f"❌ {header_path.name} sets 'lang: {tr_keys['lang']}', which loads LaTeX babel language packs "
            "not bundled in the documentbuilder image. Omit 'lang' to match the TCASVS/ASVS template."
        )
        return False

    logo_rel = tr_keys.get("titlepage-logo", "").strip().strip("\"'")
    if not logo_rel or not (base_50_dir / logo_rel).is_file():
        print(f"❌ {header_path.name} has invalid 'titlepage-logo' path '{logo_rel}' (not found under 5.0/)")
        return False

    for immutable_key in ("mainfont", "sansfont", "CJKmainfont"):
        if tr_keys.get(immutable_key) != en_keys.get(immutable_key):
            print(
                f"❌ {header_path.name} changed '{immutable_key}' from '{en_keys.get(immutable_key)}' "
                f"to '{tr_keys.get(immutable_key)}' (must match pinned container fonts)"
            )
            return False

    print(f"✅ {header_path.name} — YAML syntax and metadata keys valid")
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

    header_ok = validate_header_yaml(
        original_dir / "0x00-Header.yaml",
        translated_dir / "0x00-Header.yaml",
        base_50_dir,
    )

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
            # Smoke-test all structured exporters (JSON, Flat JSON, CSV, CycloneDX, and XML when dicttoxml2 is installed)
            try:
                json_out = tr_model.to_json()
                json_verify = tr_model.verify_json(json_out)
                if not json_verify.startswith("OK:"):
                    raise ValueError(f"JSON verification failed: {json_verify}")

                json.loads(tr_model.to_json_flat())

                csv_out = tr_model.to_csv()
                csv_verify = tr_model.verify_csv(csv_out)
                if not csv_verify.startswith("OK:"):
                    raise ValueError(f"CSV verification failed: {csv_verify}")

                json.loads(CycloneDX(json_out).to_json())

                if importlib.util.find_spec("dicttoxml2") is not None:
                    ET.fromstring(tr_model.to_xml())
            except Exception as exc:
                print(f"❌ Structured exporter smoke check failed for '{locale}': {exc}")
                parser_ok = False
            else:
                print(
                    f"✅ Parser & exporter parity OK: {tr_chapters} chapters, {tr_sections} sections, "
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
