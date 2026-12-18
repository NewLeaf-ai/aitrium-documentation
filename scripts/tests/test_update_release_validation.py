#!/usr/bin/env python3
"""Tests for scripts/update-release-validation. Run: python3 -m unittest discover -s scripts/tests"""

import copy
import importlib.machinery
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("urv", str(SCRIPTS / "update-release-validation"))
spec = importlib.util.spec_from_loader("urv", loader)
urv = importlib.util.module_from_spec(spec)
loader.exec_module(urv)

FIXTURE = json.loads((SCRIPTS / "fixtures" / "virustotal-v2.5.8.json").read_text())
PENDING_ROW = ("| **Multi-engine static scan** (VirusTotal) | Results for 2.5.8 will be published here. "
               "The most recent published scan is for 2.5.2, below. |")


def record_259():
    r = copy.deepcopy(FIXTURE)
    r["tag"], r["version"] = "v2.5.9", "2.5.9"
    for f, sha in zip(r["files"], ("1" * 64, "2" * 64)):
        f["name"] = f["name"].replace("2.5.8", "2.5.9")
        f["sha256"] = sha
        f["virustotal"]["report_url"] = "https://www.virustotal.com/gui/file/" + sha
        f["virustotal"]["analysis_date"] = "2027-01-05T09:00:00Z"
    r["files"][0]["virustotal"]["engines_total"] = 61
    return r


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        # Frozen copy of the pages as published for 2.5.8 (commit 7c4d8eb), so the tests
        # do not drift as later releases change the live pages.
        shutil.copytree(SCRIPTS / "fixtures" / "pages-2.5.8", self.root, dirs_exist_ok=True)
        self.page = self.root / urv.VALIDATION
        self.original = {p: p.read_text() for p in self.root.rglob("*.mdx")}

    def run_update(self, record, updated="December 18, 2026"):
        return urv.update_all(self.root, record, updated)

    def test_same_version_reproduces_the_published_2_5_8_section(self):
        # The page as it stood before the 2.5.8 scan was added: no results, no links.
        text = self.page.read_text()
        start = text.index("**Independent verification (VirusTotal, scanned December 18, 2026):**")
        end = text.index("## Previous release:")
        text = text[:start] + text[end:]
        text = text.replace(urv.SCAN_ROW.format(msi=62, nsis=65), PENDING_ROW)
        self.page.write_text(text)
        self.run_update(FIXTURE)
        for path, original in self.original.items():
            self.assertEqual(path.read_text(), original, path)

    def test_rerun_is_a_no_op(self):
        self.assertEqual(self.run_update(FIXTURE), [])

    def test_newer_version_demotes_the_current_release(self):
        changed = self.run_update(record_259(), updated="January 5, 2027")
        text = self.page.read_text()
        self.assertIn("## Current release: AitriumOS 2.5.9 for Windows (x64)", text)
        self.assertIn("(0/61 MSI, 0/65 NSIS)", text)
        self.assertIn("**Independent verification (VirusTotal, scanned January 5, 2027):**", text)
        prev = text[text.index("## Previous release:"):]
        self.assertTrue(prev.startswith("## Previous release: AitriumOS 2.5.8 for Windows (x64)\n\n"
                                        "Recorded December 18, 2026.\n"))
        self.assertIn("ae46a33b2266384efcb397dc1ac35e492881ff27d6b4fdb16ffca1027b122d12", prev)
        self.assertIn("[NSIS installer report (0/65)](https://www.virustotal.com/gui/file/"
                      "0639885d34855e28219cf96d9555e526131b69682df40b4936f026cb16555578)", prev)
        self.assertNotIn("2.5.2", text)
        self.assertEqual(text.count("## "), self.original[self.page].count("## "))
        cover = (self.root / urv.SITE_REVIEW).read_text()
        self.assertIn("Covers AitriumOS 2.5.9 · Updated January 5, 2027 · [Download as PDF]", cover)
        for page in ("proxy-configuration.mdx", "sftp-compatibility.mdx"):
            self.assertIn("including the current release, 2.5.9.",
                          (self.root / "security/aitrium-os" / page).read_text())
        self.assertEqual(len(changed), 4)

    def test_fixture_copies_under_scripts_are_never_rewritten(self):
        nested = self.root / "scripts" / "fixtures" / "page.mdx"
        nested.parent.mkdir(parents=True)
        nested.write_text("including the current release, 2.5.8.")
        self.run_update(record_259())
        self.assertEqual(nested.read_text(), "including the current release, 2.5.8.")

    def test_detections_are_refused_and_nothing_changes(self):
        bad = copy.deepcopy(record_259())
        bad["files"][1]["virustotal"]["malicious"] = 1
        with self.assertRaisesRegex(urv.Refused, "nsis: 1 VirusTotal detection"):
            self.run_update(bad)
        for path, original in self.original.items():
            self.assertEqual(path.read_text(), original, path)

    def test_signature_problems_are_refused(self):
        for field, value, msg in (("status", "NotSigned", "not Valid"),
                                  ("timestamped", False, "not Valid and timestamped"),
                                  ("signer_issuer", "Other CA", "Trusted Signing")):
            bad = record_259()
            bad["files"][0]["authenticode"][field] = value
            with self.assertRaisesRegex(urv.Refused, msg):
                self.run_update(bad)

    def test_report_url_must_match_hash(self):
        bad = record_259()
        bad["files"][0]["virustotal"]["report_url"] = "https://example.com/"
        with self.assertRaisesRegex(urv.Refused, "report URL"):
            self.run_update(bad)

    def test_older_version_is_refused(self):
        old = copy.deepcopy(FIXTURE)
        old["tag"] = "v2.5.2"
        with self.assertRaisesRegex(urv.Refused, "older than the current release"):
            self.run_update(old)

    def test_hand_edited_current_section_is_not_demoted(self):
        text = self.page.read_text().replace("Get-FileHash <file>", "Get-FileHash <path>")
        self.page.write_text(text)
        with self.assertRaisesRegex(urv.Refused, "edited by hand"):
            self.run_update(record_259())

    def test_unpublished_scan_is_not_demoted(self):
        text = self.page.read_text().replace(urv.SCAN_ROW.format(msi=62, nsis=65), PENDING_ROW)
        self.page.write_text(text)
        with self.assertRaisesRegex(urv.Refused, "no clean scan result"):
            self.run_update(record_259())


if __name__ == "__main__":
    unittest.main()
