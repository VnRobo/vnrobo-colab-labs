"""Run the CPU exercise against the committed ZIP without network access."""
import importlib.util
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
NOTEBOOK = json.loads((ROOT / "g1_parity.ipynb").read_text(encoding="utf-8"))
CODE = {cell["id"]: "".join(cell["source"]) for cell in NOTEBOOK["cells"] if cell["cell_type"] == "code"}


class ParityExercise(unittest.TestCase):
    def test_rejects_changed_zip_before_opening(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"changed")), patch("zipfile.ZipFile") as read:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                exec(CODE["sample"], {})
            read.assert_not_called()

    @unittest.skipUnless(importlib.util.find_spec("onnxruntime"), "Install onnxruntime to run CPU inference")
    def test_real_actor_and_independent_experiments(self):
        state = {}
        archive = (ROOT / "demo/g1-import-demo.zip").read_bytes()
        with patch("urllib.request.urlopen", return_value=io.BytesIO(archive)), redirect_stdout(io.StringIO()):
            for key in ("runtime", "sample", "compare"):
                exec(CODE[key], state)
            self.assertEqual(state["actual"].shape, (98, 29))
            self.assertEqual(state["failures"].size, 0)
            self.assertEqual(set(state["zero_failures"][:, 0]), set(range(1, 98)))
            original = state["expected"].copy()
            for sample, joint, delta, failures in [
                (98, 29, 0.001, [[97, 28]]),
                (98, 29, 0.000001, []),
                (1, 1, -0.01, [[0, 0]]),
                (98, 29, 0, []),
            ]:
                code = CODE["experiment"].replace("sample = 98", f"sample = {sample}")
                code = code.replace("joint = 29", f"joint = {joint}").replace("delta = 0.001", f"delta = {delta}")
                exec(code, state)
                self.assertEqual(state["mismatches"].tolist(), failures)
                self.assertTrue((original == state["expected"]).all())
            with self.assertRaises(ValueError):
                exec(CODE["experiment"].replace("joint = 29", "joint = 0"), state)
