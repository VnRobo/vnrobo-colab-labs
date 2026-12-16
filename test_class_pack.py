import hashlib
import unittest
from zipfile import ZipFile

from classroom.build_class_pack import HERE, ORIGIN, PACK, PDFS, build


class ClassPackTest(unittest.TestCase):
    def test_offline_kit(self):
        with ZipFile(PACK) as archive:
            self.assertEqual(archive.namelist(), ["g1-class.html", *PDFS])
            self.assertEqual(build(archive.read), PACK.read_bytes())
            page = archive.read("g1-class.html").decode()
            self.assertNotIn(ORIGIN, page)
            for name in PDFS:
                self.assertEqual(page.count(f'href="{name}"'), 1)
            with self.assertRaises(ValueError):
                build(lambda name: b"not a worksheet")

    def test_public_download(self):
        link = f"](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/{PACK.name})"
        notes = (HERE.parent / "releases/g1-class-v1.md").read_text(encoding="utf-8")
        self.assertIn(link, notes.splitlines()[0])
        self.assertIn(hashlib.sha256(PACK.read_bytes()).hexdigest(), notes)
        self.assertIn(link, (HERE.parent / "README.md").read_text(encoding="utf-8"))
