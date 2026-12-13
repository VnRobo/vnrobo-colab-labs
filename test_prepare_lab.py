"""Synthetic fixtures only. No network, accelerator or ONNX runtime needed."""
import hashlib
import json
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings
from zipfile import ZIP_DEFLATED, ZipFile

from prepare_lab import LIMITS, REVISION, SCENE_SHA, main, prepare


class PrepareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.archive = Path(tmp.name) / "sample.zip"
        joints = [f"joint_{i}" for i in range(29)]
        contract = json.dumps({"jointOrder": joints}).encode()
        # Substitute only the fixture's pin. Still compute both file digests.
        pin = patch("prepare_lab.CONTRACT_SHA", hashlib.sha256(contract).hexdigest())
        pin.start()
        self.addCleanup(pin.stop)
        sample = {"obs": [[0] * 103], "actions": [[0.5] * 29]}
        self.files = {
            "actor.onnx": b"fixture",
            "control-contract.json": contract,
            "parity-vectors.json": json.dumps([sample] * 98).encode(),
        }
        self.files["manifest.json"] = json.dumps({
            "format": "vnrobo-playground-onnx-v1", "environment": "G1JoystickFlatTerrain",
            "playgroundRevision": REVISION, "sceneSha256": SCENE_SHA, "actionJointsInOrder": joints,
            "input": {"name": "obs", "dtype": "float32", "shape": [1, 103]},
            "output": {"name": "actions", "dtype": "float32", "shape": [1, 29]},
            "opset": 17, "irVersion": 9,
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

    def test_check_only_never_extracts(self):
        for valid in (True, False):
            if not valid:
                self.files["parity-vectors.json"] = json.dumps([{}] * 98).encode()
            self.write_zip()
            with patch("sys.argv", ["prepare_lab.py", "--check-only", str(self.archive)]), \
                    patch("sys.stdout", new_callable=io.StringIO) as out, \
                    patch("sys.stderr", new_callable=io.StringIO) as err:
                if valid:
                    main()
                    self.assertIn("98 samples", out.getvalue())
                else:
                    with self.assertRaises(SystemExit) as exit_info:
                        main()
                    self.assertEqual(exit_info.exception.code, 1)
                    self.assertIn("Sample 1, obs", err.getvalue())
            self.assertEqual(list(self.archive.parent.iterdir()), [self.archive])

    def test_incompatible_manifest(self):
        original = json.loads(self.files["manifest.json"])
        for key, value in [("playgroundRevision", "old"), ("sceneSha256", "other"),
                           ("controlContractSha256", "other"), ("opset", 16), ("irVersion", 8),
                           ("actionJointsInOrder", original["actionJointsInOrder"][::-1]),
                           ("input", dict(original["input"], shape=[True, 103])),
                           ("output", dict(original["output"], dtype="float64"))]:
            with self.subTest(key=key):
                self.files["manifest.json"] = json.dumps({**original, key: value}).encode()
                self.write_zip()
                with self.assertRaises(ValueError):
                    prepare(self.archive)
        self.assertEqual(list(self.archive.parent.iterdir()), [self.archive])

    def test_last_sample_errors(self):
        original = self.files["parity-vectors.json"]
        for key, value in [("obs", []), ("actions", [0] * 29), ("obs", [[0] * 102]),
                           ("actions", [[0] * 28 + [1.01]]), ("actions", [[-1.1] * 29]),
                           ("obs", [[True] * 103]), ("obs", [[1e39] * 103]),
                           ("obs", [[float("nan")] * 103]), ("obs", [["1"] * 103])]:
            with self.subTest(key=key, value=str(value)[:15]):
                rows = json.loads(original)
                rows[-1][key] = value
                self.files["parity-vectors.json"] = json.dumps(rows).encode()
                self.write_zip()
                with self.assertRaisesRegex(ValueError, f"Sample 98, {key}"):
                    prepare(self.archive)
        self.assertEqual(list(self.archive.parent.iterdir()), [self.archive])
