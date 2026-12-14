"""Run with Python, ReportLab and the pdfinfo/pdftotext utilities from Poppler."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class WalkPrintTest(unittest.TestCase):
    def test_rebuild(self):
        # Run the generator in a disposable directory so the checkout is untouched.
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "build_walk.py"
            script.write_bytes((HERE / script.name).read_bytes())
            subprocess.run([sys.executable, str(script)], check=True)
            for original in HERE.glob("walk-*.pdf"):
                self.assertEqual((Path(folder) / original.name).read_bytes(), original.read_bytes(),
                                 f"Rebuild {original.name} with ReportLab 3.6.8 and DejaVu Sans 2.37")

    def test_handouts(self):
        index = (HERE.parent / "README.md").read_text(encoding="utf-8")
        for locale, prefix in (("vi", ""), ("en", "/en")):
            for role in ("student", "teacher"):
                path = HERE / f"walk-{role}-{locale}.pdf"
                with self.subTest(file=path.name):
                    self.assertIn(f"(classroom/{path.name})", index)
                    info = subprocess.check_output(["pdfinfo", path], text=True)
                    self.assertRegex(info, r"(?m)^Pages:\s+1$")
                    self.assertRegex(info, r"(?m)^Page size:.*\(A4\)$")
                    links = subprocess.check_output(["pdfinfo", "-url", path], text=True)
                    text = subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)
                    if role == "student":
                        url = f"https://app.vnrobo.com{prefix}/lab-preview#height-task"
                        self.assertNotIn("1/6", text)
                        self.assertNotIn("2/6", text)
                        self.assertIn("≤ 10 mm", text)
                        self.assertIn("≤ 5°", text)
                        self.assertEqual(re.findall(r"(?m)^\s*([1-6])\s+\D.*?\s+(3 mm|—)\s+(2°|12°|—)\s*$", text),
                                         [("1", "3 mm", "2°"), ("2", "3 mm", "2°"),
                                          ("3", "3 mm", "12°"), ("4", "3 mm", "2°"),
                                          ("5", "—", "—"), ("6", "—", "2°")])
                    else:
                        url = f"https://vnrobo.com{prefix}/contact?interest=classes-projects#name"
                        self.assertIn(f"({url})", index)
                        self.assertIn("1/6", text)
                        self.assertIn("2/6", text)
                        verdicts = re.findall(r"(?m)^\s*[1-6]\s+(Pass|Fail|Đạt|Trượt)\s", text)
                        expected = ["Pass"] + ["Fail"]*5 if prefix else ["Đạt"] + ["Trượt"]*5
                        self.assertEqual(verdicts, expected)
                    self.assertEqual(re.findall(r"https?://\S+", links), [url])


if __name__ == "__main__":
    unittest.main()
