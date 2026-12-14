"""Offline checks for the published lab links. Never download a counted asset."""
import hashlib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
REPO = "VnRobo/vnrobo-colab-labs"


class ReleaseNotesTest(unittest.TestCase):
    def test_download_identity(self):
        for lab in ("g1-class", "fleet-battery", "fleet-battery-v2", "g1-sampling", "fleet-triage", "walk-score"):
            with self.subTest(lab=lab):
                tag = lab if lab.endswith("-v2") else lab + "-v1"
                page = (ROOT / "releases" / (tag + ".md")).read_text(encoding="utf-8")
                filename = lab.removesuffix("-v2") + ".html"
                folder = ROOT / "releases/v1" if lab == "fleet-battery" else ROOT
                digest = hashlib.sha256((folder / filename).read_bytes()).hexdigest()
                self.assertIn(f"SHA-256 `{digest}`", page)
                self.assertEqual(re.findall(r"\((https://github.com/[^)]+/releases/download/[^)]+)\)", page),
                                 [f"https://github.com/{REPO}/releases/download/{tag}/{filename}"])

    def test_fleet_setup_and_quote(self):
        fleet = (ROOT / "README.md").read_text(encoding="utf-8").split("## Fleet Monitor · CPU")[1]
        for prefix in ("", "/en"):
            self.assertIn(f"](https://app.vnrobo.com{prefix}/onboarding/robot)", fleet)
            self.assertIn(f"](https://vnrobo.com{prefix}/contact?interest=fleet-quote#name)", fleet)

    def test_localized_destinations(self):
        for lab in ("g1-class", "fleet-battery", "fleet-battery-v2", "g1-sampling", "walk-score", "fleet-triage"):
            tag = lab if lab.endswith("-v2") else lab + "-v1"
            page = (ROOT / "releases" / (tag + ".md")).read_text(encoding="utf-8")
            vi, en = page.split("### Tiếng Việt")[1].split("### English")
            for language, prefix, section in (("vi", "", vi), ("en", "/en", en)):
                with self.subTest(lab=lab, language=language):
                    links = re.findall(r"\]\(([^)]+)\)", section)
                    contact = f"https://vnrobo.com{prefix}/contact"
                    if lab in ("fleet-triage", "fleet-battery", "fleet-battery-v2"):
                        if lab == "fleet-battery":
                            self.assertEqual(links.pop(0), f"https://github.com/{REPO}/releases/tag/fleet-battery-v2")
                        if lab == "fleet-triage":
                            self.assertEqual(links.pop(0), f"https://github.com/{REPO}/releases/tag/fleet-battery-v1")
                        self.assertEqual(links, ["https://app.vnrobo.com" + (prefix or "/") + "#fleet-sample",
                                                 f"https://app.vnrobo.com{prefix}/onboarding/robot",
                                                 contact + "?interest=fleet-quote#name"])
                        continue
                    self.assertEqual(links[-1], contact + "?interest=classes-projects#name")
                    if lab == "g1-class":
                        self.assertEqual(links[:-1], [f"https://app.vnrobo.com{prefix}/lab-preview"])
                    elif lab == "g1-sampling":
                        self.assertEqual(links.pop(0), f"https://github.com/{REPO}/releases/tag/g1-class-v1")
                        self.assertEqual(links[:-1], [f"https://app.vnrobo.com{prefix}/lab-preview#lab-preview-worksheet"])
                    else:
                        self.assertEqual(len(links), 3)
                        for role, url in zip(("student", "teacher"), links):
                            path = f"classroom/walk-{role}-{language}.pdf"
                            self.assertRegex(url, rf"^https://raw\.githubusercontent\.com/{REPO}/[0-9a-f]{{40}}/{re.escape(path)}$")
                            self.assertTrue((ROOT / path).is_file())


if __name__ == "__main__":
    unittest.main()
