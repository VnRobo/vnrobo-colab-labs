from pathlib import Path
import unittest
from zipfile import ZipFile

from classroom.build_bundles import HERE, bundle


class BundleTest(unittest.TestCase):
    def test_downloads(self):
        expected = {"student/README.txt", "student/g1-sampling.html"}
        for role in ("student", "teacher"):
            path = HERE / f"g1-{role}.zip"
            self.assertEqual(path.read_bytes(), bundle(teacher=role == "teacher"))
            if role == "teacher":
                expected.update(("README.txt", "session.html"))
            expected.update(f"{role}/sampling-{role}-{lang}.pdf" for lang in ("vi", "en"))
            with ZipFile(path) as archive:
                self.assertCountEqual(archive.namelist(), expected)
                self.assertIsNone(archive.testzip())
                if role == "teacher":
                    self.assertEqual(archive.read("session.html"), (HERE / "session.html").read_bytes())
                self.assertEqual(archive.read("student/g1-sampling.html"),
                                 (HERE.parent / "g1-sampling.html").read_bytes())
                for name in expected:
                    if name.endswith(".pdf"):
                        self.assertEqual(archive.read(name), (HERE / name.split("/")[1]).read_bytes())
                self.assertNotIn(b"teacher", archive.read("student/README.txt"))
            url = f"https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/{path.name}"
            for doc in ("README.md", "releases/g1-sampling-v2.md"):
                self.assertIn(f"]({url})", (HERE.parent / doc).read_text(encoding="utf-8"))

    def test_walk_classroom_downloads(self):
        from classroom.build_bundles import walk_bundle

        student = {"student/README.txt", "student/walk-score.html", "student/walk-target.html",
                   "student/walk-student-vi.pdf", "student/walk-student-en.pdf"}
        teacher = {"README.txt", "walk-votes.html", "teacher/walk-teacher-vi.pdf", "teacher/walk-teacher-en.pdf"}
        for role in ("student", "teacher"):
            with self.subTest(role=role):
                path = HERE / f"walk-{role}.zip"
                self.assertEqual(path.read_bytes(), walk_bundle(teacher=role == "teacher"))
                with ZipFile(path) as archive:
                    self.assertCountEqual(archive.namelist(), student | teacher if role == "teacher" else student)
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(archive.read("student/walk-score.html"),
                                     (HERE.parent / "walk-score.html").read_bytes())
                    for name in archive.namelist():
                        if name.endswith(".pdf"):
                            self.assertEqual(archive.read(name), (HERE / Path(name).name).read_bytes())
                    guide = archive.read("student/README.txt").decode()
                    self.assertEqual(archive.read("student/walk-target.html"),
                                     (HERE / "walk-target.html").read_bytes())
                    self.assertIn("walk-target.html", guide)
                    for text in ("10 mm", "11°", "12°", "Chấm bài", "Check answers"):
                        self.assertIn(text, guide)
                    self.assertNotIn("teacher", guide)
                    if role == "teacher":
                        self.assertIn("Share only", archive.read("README.txt").decode())
                        self.assertEqual(archive.read("walk-votes.html"), (HERE / "walk-votes.html").read_bytes())
                url = f"https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/{path.name}"
                for doc in ("README.md", "releases/walk-score-v2.md"):
                    self.assertIn(f"]({url})", (HERE.parent / doc).read_text(encoding="utf-8"))
