"""Offline checks for the published lab links. Never download a counted asset."""
import hashlib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
REPO = "VnRobo/vnrobo-colab-labs"


class ReleaseNotesTest(unittest.TestCase):
    def test_browser_challenge_precedes_gpu_setup(self):
        page = (ROOT / "README.md").read_text(encoding="utf-8")
        intro, rest = page.split("## Walk to Grasp", 1)
        links = re.findall(r"\]\(([^)]+)\)", intro)
        self.assertEqual(links[:2], [
            f"https://app.vnrobo.com{prefix}/lab-preview#height-task" for prefix in ("", "/en")
        ])
        self.assertIn(f"https://colab.research.google.com/github/{REPO}/blob/main/g1_locomotion_training.ipynb", links)
        self.assertIn("https://app.vnrobo.com/notebooks/g1_locomotion_training.ipynb", links)
        headings = re.findall(r"^#{2,3} (.+)$", rest, re.MULTILINE)
        anchors = ["#" + h.lower().replace("·", "").replace(" ", "-") for h in headings]
        jumps = [link for link in links if link.startswith("#")]
        self.assertEqual(len(set(jumps)), 5)
        for jump in jumps:
            self.assertEqual(anchors.count(jump), 1, jump)

    def test_download_identity(self):
        for lab in ("g1-class", "fleet-battery", "fleet-battery-v2", "fleet-battery-v3", "fleet-battery-v4", "g1-sampling", "g1-sampling-v2", "fleet-triage", "fleet-triage-v2", "walk-score", "walk-score-v2"):
            with self.subTest(lab=lab):
                tag = lab if lab.endswith(("-v2", "-v3", "-v4")) else lab + "-v1"
                page = (ROOT / "releases" / (tag + ".md")).read_text(encoding="utf-8")
                filename = lab.removesuffix("-v2").removesuffix("-v3").removesuffix("-v4") + ".html"
                folder = ROOT / "releases/v1" if lab in ("fleet-triage", "fleet-battery", "g1-sampling", "g1-class", "walk-score") else ROOT
                if lab == "fleet-battery-v2":
                    folder = ROOT / "releases/v2"
                if lab == "fleet-battery-v3":
                    folder = ROOT / "releases/v3"
                digest = hashlib.sha256((folder / filename).read_bytes()).hexdigest()
                self.assertIn(f"SHA-256 `{digest}`", page)
                self.assertEqual(re.findall(r"\((https://github.com/[^)]+/releases/download/[^)]+)\)", page),
                                 [f"https://github.com/{REPO}/releases/download/{tag}/{filename}"])

    def test_walk_download(self):
        page = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"](https://github.com/{REPO}/releases/download/walk-score-v2/walk-score.html)", page)
        self.assertNotIn("/download/walk-score-v1/", page)

    def test_g1_entry_points(self):
        releases = f"https://github.com/{REPO}/releases"
        for name in ("README.md", "g1_sampling.ipynb"):
            source = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(f"]({releases}/download/g1-sampling-v2/g1-sampling.html)", source)
            self.assertNotIn("/download/g1-sampling-v1/", source)
        legacy = (ROOT / "releases/g1-sampling-v1.md").read_text(encoding="utf-8")
        self.assertIn(f"]({releases}/tag/g1-sampling-v2)", legacy.splitlines()[0])

    def test_fleet_setup_and_quote(self):
        fleet = (ROOT / "README.md").read_text(encoding="utf-8").split("## Fleet Monitor · CPU")[1]
        for prefix in ("", "/en"):
            self.assertIn(f"](https://app.vnrobo.com{prefix}/onboarding/robot)", fleet)
            self.assertIn(f"](https://vnrobo.com{prefix}/contact?interest=fleet-quote#name)", fleet)

    def test_fleet_shift_answer(self):
        page = (ROOT / "releases/fleet-triage-v1.md").read_text(encoding="utf-8")
        vi, en = page.split("### Tiếng Việt")[1].split("### English")
        for section, separator in ((vi, "."), (en, ",")):
            prompt, answer = section.split("<details>")
            answer, followup = answer.split("</details>")
            self.assertIn("30", prompt)
            for seconds in (30, 60):
                total = 3 * len(range(0, 8 * 3600, seconds))
                self.assertIn(f"{total:,}".replace(",", separator), answer)
            self.assertLess(followup.index("#pricing"), followup.index("fleet-quote"))

    def test_localized_destinations(self):
        for lab in ("g1-class", "fleet-battery", "fleet-battery-v2", "fleet-battery-v3", "fleet-battery-v4", "g1-sampling", "g1-sampling-v2", "walk-score", "walk-score-v2", "fleet-triage", "fleet-triage-v2"):
            tag = lab if lab.endswith(("-v2", "-v3", "-v4")) else lab + "-v1"
            page = (ROOT / "releases" / (tag + ".md")).read_text(encoding="utf-8")
            vi, en = page.split("### Tiếng Việt")[1].split("### English")
            for language, prefix, section in (("vi", "", vi), ("en", "/en", en)):
                with self.subTest(lab=lab, language=language):
                    links = re.findall(r"\]\(([^)]+)\)", section)
                    contact = f"https://vnrobo.com{prefix}/contact"
                    if lab in ("fleet-triage", "fleet-triage-v2", "fleet-battery", "fleet-battery-v2", "fleet-battery-v3", "fleet-battery-v4"):
                        if lab in ("fleet-battery", "fleet-triage"):
                            self.assertEqual(links.pop(0), f"https://github.com/{REPO}/releases/tag/fleet-battery-v2")
                        if lab == "fleet-triage-v2":
                            self.assertEqual(links.pop(0), f"https://github.com/{REPO}/releases/tag/fleet-battery-v3")
                        if lab in ("fleet-triage", "fleet-triage-v2"):
                            self.assertEqual(links[2:4], [
                                "https://app.vnrobo.com" + (prefix or "/") + "#pricing",
                                f"https://colab.research.google.com/github/{REPO}/blob/main/fleet_trial.ipynb#scrollTo=fleet-shift",
                            ])
                            del links[2:4]
                        scenarios = {
                            "fleet-triage": ("9/5", "9/6"),
                            "fleet-triage-v2": ("9/5", "9/6"),
                            "fleet-battery": ("9/6", "9/0"),
                            "fleet-battery-v2": ("9/6", "45/0"),
                            "fleet-battery-v3": ("9/5", "9/6"),
                            "fleet-battery-v4": ("20/0", "19/0"),
                        }
                        sample = "https://app.vnrobo.com" + (prefix or "/") + "#fleet-sample/"
                        self.assertEqual(links, [
                            *(sample + reading for reading in scenarios[lab]),
                            f"https://app.vnrobo.com{prefix}/onboarding/robot",
                            contact + "?interest=fleet-quote#name",
                        ])
                        continue
                    self.assertEqual(links[-1], contact + "?interest=classes-projects#name")
                    if lab == "g1-class":
                        self.assertEqual(links[:-1], [f"https://app.vnrobo.com{prefix}/lab-preview"])
                    elif lab in ("g1-sampling", "g1-sampling-v2"):
                        if lab == "g1-sampling-v2":
                            for role in ("student", "teacher"):
                                path = f"classroom/sampling-{role}-{language}.pdf"
                                self.assertEqual(links.pop(0), f"https://raw.githubusercontent.com/{REPO}/main/{path}")
                                self.assertTrue((ROOT / path).is_file())
                            self.assertEqual(links.pop(0), f"https://app.vnrobo.com{prefix}/lab-preview#height-task")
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
