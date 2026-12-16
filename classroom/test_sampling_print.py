"""Run with python3 -B classroom/test_sampling_print.py (ReportLab and Poppler)."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class SamplingTest(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            for script in ("build_walk.py", "build_sampling.py"):
                shutil.copyfile(HERE / script, Path(tmp) / script)
            subprocess.run([sys.executable, "-B", "build_sampling.py"], cwd=tmp, check=True)
            files = list(Path(tmp).glob("sampling-*.pdf"))
            self.assertEqual(len(files), 4)
            for path in files:
                self.assertEqual(path.read_bytes(), (HERE / path.name).read_bytes())

    def test_sheets(self):
        readme = (HERE.parent / "README.md").read_text()
        release = (HERE.parent / "releases/g1-sampling-v2.md").read_text()
        lab = (HERE.parent / "g1-sampling.html").read_text()
        self.assertIn("[0,10,20,10,0,-10,-20,-10]", lab)
        for locale, prefix in (("vi", ""), ("en", "/en")):
            for role in ("student", "teacher"):
                f = HERE / f"sampling-{role}-{locale}.pdf"
                with self.subTest(file=f.name):
                    self.assertEqual(readme.count(f"(classroom/{f.name})"), 1)
                    link = f"https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/{f.name}"
                    self.assertEqual(release.count(f"({link})"), 1)
                    info = subprocess.check_output(["pdfinfo", f], text=True)
                    self.assertRegex(info, r"(?m)^Pages:\s+1$")
                    self.assertRegex(info, r"(?m)^Page size:.*\(A4\)$")
                    text = " ".join(subprocess.check_output(
                        ["pdftotext", "-layout", f, "-"], text=True).split())
                    self.assertIn("0 +10 +20 +10 0 −10 −20 −10", text)
                    links = subprocess.check_output(["pdfinfo", "-url", f], text=True)
                    if role == "teacher":
                        url = f"https://vnrobo.com{prefix}/contact?interest=classes-projects#name"
                        for row in ("A 200 0 0, 200 0 mm", "B 100 0 0, 100, 200, 300 20 mm",
                                    "C 100 50 50, 150, 250, 350 10 mm", "150 ms 200 690 mm",
                                    "151 ms 201", "201 > 200"):
                            self.assertIn(row, text)
                    else:
                        url = "https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/g1-sampling-v2"
                        self.assertIn("A 200 0 B 100 0 C 100 50", text)
                        self.assertIn("150 ms 151 ms", text)
                        self.assertNotIn("690", text)
                        self.assertNotIn("201", text)
                    self.assertEqual(re.findall(r"https?://\S+", links), [url])


if __name__ == "__main__":
    unittest.main()
