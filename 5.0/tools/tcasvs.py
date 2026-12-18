#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""TCASVS document parser and converter class.

Adapted from the ASVS parser by Bernhard Mueller, Jonny Schnittger, and Josh Grossman.
Modified for the TCASVS table format (| V1.2.3 | Description | Level | Source |).

Copyright (c) 2024 OWASP Foundation

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import os
import re
import json
import csv
from xml.sax.saxutils import escape
from dicttoxml2 import dicttoxml

try:
    from StringIO import StringIO
except ImportError:
    from io import StringIO


class TCASVS:
    """Parser for TCASVS markdown files in ASVS 5.0.0 table format."""

    def __init__(self, language):
        self.language = language
        self.standard = {
            "Name": "Thick Client Application Security Verification Standard",
            "ShortName": "TCASVS",
            "Version": "",
            "Description": (
                "The OWASP Thick Client Application Security Verification Standard "
                "(TCASVS) provides a basis for testing thick client application technical "
                "security controls and provides developers with a list of requirements "
                "for secure development."
            ),
            "Requirements": [],
        }
        self.flat_requirements = []

        self._parse_metadata()
        self._parse_version()
        self._parse_chapters()

    def get_prefix(self):
        """Return localized chapter/requirement prefixes when needed (ASVS convention)."""
        prefix_char1 = prefix_char2 = "V"
        prefix_char1_b = ""
        lang_code = os.path.basename(os.path.normpath(self.language)).lower()
        if lang_code == "ar":
            prefix_char1 = "ت"
            prefix_char1_b = ":"
            prefix_char2 = "ق"
        return prefix_char1, prefix_char2, prefix_char1_b

    def _is_english(self):
        lang_code = os.path.basename(os.path.normpath(self.language)).lower()
        return lang_code == "en"

    def _parse_metadata(self):
        """Extract localized Name and Description for non-English translations."""
        if self._is_english():
            return

        header_path = os.path.join(self.language, "0x00-Header.yaml")
        title_regex = re.compile(r'^\s*title:\s*"?([^"\r\n]+)"?\s*$')
        if os.path.exists(header_path):
            with open(header_path, encoding="utf8") as f:
                for line in f:
                    m = title_regex.match(line)
                    if m:
                        self.standard["Name"] = m.group(1).strip()
                        break

        frontispiece = os.path.join(self.language, "0x01-Frontispiece.md")
        if os.path.exists(frontispiece):
            with open(frontispiece, encoding="utf8") as f:
                content = f.read()
            # Capture the first paragraph under the first level-2 section (About the Standard)
            about_match = re.search(r"^##\s+[^\r\n]+\r?\n\r?\n([^\r\n#]+)", content, re.MULTILINE)
            if about_match:
                self.standard["Description"] = about_match.group(1).strip()

    def _parse_version(self):
        """Extract version from Frontispiece, falling back to English if localized."""
        candidates = [os.path.join(self.language, "0x01-Frontispiece.md")]
        parent_dir = os.path.dirname(os.path.abspath(self.language))
        en_fallback = os.path.join(parent_dir, "en", "0x01-Frontispiece.md")
        if en_fallback not in candidates:
            candidates.append(en_fallback)

        version_regex = re.compile(r"Version\s+(\d+(?:\.\d+){2})", re.IGNORECASE)
        semver_line_regex = re.compile(r"\b(\d+\.\d+\.\d+)\b")

        for path in candidates:
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf8") as f:
                text = f.read()
            m = version_regex.search(text)
            if not m:
                m = semver_line_regex.search(text)
            if m:
                self.standard["Version"] = m.group(1)
                return

    def _parse_chapters(self):
        """Parse all chapter files matching the 0xNN-V pattern."""
        prefix_char1, prefix_char2, prefix_char1_b = self.get_prefix()
        ch_prefix_pattern = f"(?:V|{re.escape(prefix_char1)})"
        req_prefix_pattern = f"(?:V|{re.escape(prefix_char2)})"

        # Regex for the TCASVS table format:
        # | V1.2.3 | Description text | 1 | TASVS |
        req_regex = re.compile(
            rf"^\|\s*{req_prefix_pattern}([\d.]+)\s*\|"  # ID (e.g., V1.2.3)
            r"\s*(.*?)\s*\|"                             # Description
            r"\s*([123]?)\s*\|"                         # Level (1, 2, 3, or blank)
        )

        chapter_heading_regex = re.compile(
            rf"^#\s+{ch_prefix_pattern}(\d+){re.escape(prefix_char1_b)}\s+(.*)"
        )
        section_regex = re.compile(rf"^##\s+{req_prefix_pattern}(\d+)\.(\d+)\s+[—–-]\s+(.*)")
        # Also match section headings without dash: ## V2.1 Section Name
        section_regex_alt = re.compile(rf"^##\s+{req_prefix_pattern}(\d+)\.(\d+)\s+(.*)")
        filename_regex = re.compile(r"0x\d{2}-(V(\d+))-(.*)\.md$")

        for file in sorted(os.listdir(self.language)):
            if not re.match(r"0x\d{2}-V", file):
                continue

            m = filename_regex.search(file)
            if not m:
                continue

            chapter = {
                "Shortcode": m.group(1),
                "Ordinal": int(m.group(2)),
                "ShortName": m.group(3).replace("-", " "),
                "Name": "",
                "Items": [],
            }

            current_section = None

            with open(os.path.join(self.language, file), encoding="utf8") as f:
                for line in f:
                    # Chapter heading
                    ch_match = chapter_heading_regex.match(line)
                    if ch_match:
                        chapter["Name"] = ch_match.group(2).strip()
                        continue

                    # Section heading (with dash separator)
                    sec_match = section_regex.match(line)
                    if not sec_match:
                        sec_match = section_regex_alt.match(line)
                    if sec_match:
                        current_section = {
                            "Shortcode": f"V{sec_match.group(1)}.{sec_match.group(2)}",
                            "Ordinal": int(sec_match.group(2)),
                            "Name": sec_match.group(3).strip(),
                            "Items": [],
                        }
                        chapter["Items"].append(current_section)
                        continue

                    # Requirement row
                    req_match = req_regex.match(line)
                    if req_match and current_section is not None:
                        req_id = req_match.group(1)
                        description = req_match.group(2).strip()
                        level_str = req_match.group(3).strip()

                        # Derive per-level applicability from the single
                        # numeric Level column (lowest applicable level).
                        int_level = int(level_str) if level_str.isdigit() else 99
                        l1 = "✓" if int_level <= 1 else ""
                        l2 = "✓" if int_level <= 2 else ""
                        l3 = "✓" if int_level <= 3 else ""

                        req = {
                            "Shortcode": f"V{req_id}",
                            "Ordinal": int(req_id.rsplit(".", 1)[1]),
                            "Description": description,
                            "L1": {"Required": l1 == "✓", "Requirement": l1},
                            "L2": {"Required": l2 == "✓", "Requirement": l2},
                            "L3": {"Required": l3 == "✓", "Requirement": l3},
                        }

                        current_section["Items"].append(req)

                        # Flat representation
                        self.flat_requirements.append({
                            "chapter_id": chapter["Shortcode"],
                            "chapter_name": chapter["Name"],
                            "section_id": current_section["Shortcode"],
                            "section_name": current_section["Name"],
                            "req_id": f"V{req_id}",
                            "req_description": description,
                            "level1": l1,
                            "level2": l2,
                            "level3": l3,
                        })

            self.standard["Requirements"].append(chapter)

    # --- Export methods ---

    def to_json(self):
        """Export as structured JSON."""
        return json.dumps(self.standard, indent=2, ensure_ascii=False)

    def to_json_flat(self):
        """Export as flat JSON array of requirements."""
        output = {
            "Name": self.standard["Name"],
            "ShortName": self.standard["ShortName"],
            "Version": self.standard["Version"],
            "requirements": self.flat_requirements,
        }
        return json.dumps(output, indent=2, ensure_ascii=False)

    def to_csv(self):
        """Export as CSV."""
        si = StringIO()
        writer = csv.writer(si, lineterminator="\n")
        writer.writerow([
            "chapter_id", "chapter_name", "section_id", "section_name",
            "req_id", "req_description", "level1", "level2", "level3",
        ])
        for req in self.flat_requirements:
            writer.writerow([
                req["chapter_id"],
                req["chapter_name"],
                req["section_id"],
                req["section_name"],
                req["req_id"],
                req["req_description"],
                req["level1"],
                req["level2"],
                req["level3"],
            ])
        return si.getvalue()

    def to_xml(self):
        """Export as XML."""
        xml_str = dicttoxml(self.standard, custom_root="tcasvs", attr_type=False)
        return xml_str.decode("utf-8")

    def verify_json(self, json_str):
        """Verify JSON output is valid and contains expected structure."""
        try:
            data = json.loads(json_str)
            assert "Requirements" in data
            assert len(data["Requirements"]) > 0
            total_reqs = sum(
                len(req["Items"])
                for chapter in data["Requirements"]
                for req in chapter["Items"]
            )
            return f"OK: {len(data['Requirements'])} chapters, {total_reqs} requirements"
        except (json.JSONDecodeError, AssertionError, KeyError) as e:
            return f"FAIL: {e}"

    def verify_csv(self, csv_str):
        """Verify CSV output."""
        reader = csv.reader(StringIO(csv_str))
        rows = list(reader)
        if len(rows) < 2:
            return "FAIL: No data rows"
        return f"OK: {len(rows) - 1} requirements"
