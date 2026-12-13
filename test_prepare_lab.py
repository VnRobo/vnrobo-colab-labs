"""Synthetic fixtures only. No network, accelerator or ONNX runtime needed."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import warnings
from zipfile import ZIP_DEFLATED, ZipFile

from prepare_lab import LIMITS, prepare


class PrepareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.archive = Path(tmp.name) / "sample.zip"
        self.files = {
            "actor.onnx": b"fixture",
            "control-contract.json": b"{}",
            "parity-vectors.json": json.dumps([{}] * 98).encode(),
        }
        self.files["manifest.json"] = json.dumps({
            "format": "vnrobo-playground-onnx-v1", "environment": "G1JoystickFlatTerrain",
            "controlContractFile": "control-contract.json", "paritySamples": 98,
            "sha256": hashlib.sha256(self.files["actor.onnx"]).hexdigest(),
            "controlContractSha256": hashlib.sha256(self.files["control-contract.json"]).hexdigest(),
        }).encode()

    def write_zip(self):
        with ZipFile(self.archive, "w", compression=ZIP_DEFLATED) as bundle:
            for name, data in self.files.items():
                bundle.writestr("onnx-export/" + name, data)
            bundle.writestr("trainer.log", "private")
            bundle.writestr("onnx-export/export-requirements.txt", "unused")

    def test_separate_runs_copy_exactly_four_files(self):
        self.write_zip()
        first = prepare(self.archive)
        second = prepare(self.archive)
        self.assertNotEqual(first, second)
        for output in (first, second):
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, self.files)

    def test_rejects_incomplete_or_mixed_export_before_writing(self):
        for name in LIMITS:
            data = self.files.pop(name)
            with self.subTest(missing=name):
                self.write_zip()
                with self.assertRaises(ValueError):
                    prepare(self.archive)
            self.files[name] = b"[]" if name.endswith(".json") else b"changed"
            with self.subTest(changed=name):
                self.write_zip()
                with self.assertRaises(ValueError):
                    prepare(self.archive)
            self.files[name] = data
        self.assertEqual(list(self.archive.parent.iterdir()), [self.archive])

    def test_duplicate_and_oversize(self):
        self.write_zip()
        with ZipFile(self.archive, "a") as bundle, warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            bundle.writestr("onnx-export/actor.onnx", b"fixture")
        with self.assertRaisesRegex(ValueError, "Expected one"):
            prepare(self.archive)
        self.files["manifest.json"] = b" " * (LIMITS["manifest.json"] + 1)
        self.write_zip()
        with self.assertRaisesRegex(ValueError, "larger"):
            prepare(self.archive)
