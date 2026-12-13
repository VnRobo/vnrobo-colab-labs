"""Check the executable notebook cell without downloading or running remote code."""

import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


class FleetTrialTests(unittest.TestCase):
    def setUp(self):
        notebook = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text())
        cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0]["outputs"], [])
        self.code = "".join(cells[0]["source"])

    def test_corrupt_downloads_stop_before_execution(self):
        for index in (0, 1):
            response = MagicMock()
            response.__enter__.return_value.raw.read.return_value = b"changed"
            with self.subTest(index=index), patch("requests.get", return_value=response), \
                    patch("subprocess.run") as run, patch("hashlib.sha256") as sha:
                # Simulate a verified wheel when checking the second download.
                matching = "9ece2286c500f144629ccb0f6949b297e2b3ae65d7c7bbe21af5a8177d459ca4"
                sha.return_value.hexdigest.side_effect = [matching] * index + ["wrong"]
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    exec(self.code, {})
                run.assert_not_called()
