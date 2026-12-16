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
