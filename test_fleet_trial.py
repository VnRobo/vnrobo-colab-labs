"""Check the executable notebook cells without downloading or running remote code."""

import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


class FleetTrialTests(unittest.TestCase):
    def setUp(self):
        notebook = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text())
        ids = [cell["id"] for cell in notebook["cells"]]
        self.assertEqual(len(set(ids)), len(ids))
        cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(cells), 4)
        self.episodes = "".join(cells[3]["source"])
        self.queue = "".join(cells[2]["source"])
        for cell in cells:
            self.assertEqual(cell["outputs"], [])
        self.practice = "".join(cells[1]["source"])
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

    def test_sample_alerts(self):
        scope = {}
        with patch("builtins.print") as output:
            exec(self.practice, scope)
        sample = scope["fleet_sample"]
        missing = ("no_heartbeat", "warning")
        history = ("low_battery", "info")
        self.assertEqual(scope["alerts"], [missing, history])
        self.assertEqual(output.call_count, 3)
        self.assertEqual(sample(5, 9), [("low_battery", "critical")])
        self.assertEqual(sample(5, 10), [("low_battery", "warning")])
        self.assertEqual(sample(0, 19), [("low_battery", "warning")])
        self.assertEqual(sample(0, 20), [])
        self.assertEqual(sample(6, 20), [missing])
        self.assertEqual(sample(10, 0), [missing, history])
        for values in [(-1, 0), (11, 50), (0, -1), (0, 101), (0.5, 1), (0, True)]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                sample(*values)

    def test_battery_episodes_and_csv(self):
        scope = {}
        with self.assertRaisesRegex(RuntimeError, "Run the alert cell"):
            exec(self.episodes, scope)
        with patch("builtins.print") as output, patch("requests.get") as network:
            exec(self.practice, scope)
            exec(self.episodes, scope)
            output.assert_any_call("batteryLevel", 20, 10, 9, 45, 19, sep="\n")
            network.assert_not_called()
        self.assertEqual(scope["alert_rows"], 3)
        self.assertEqual(scope["episodes"], [(2, 3, 9), (5, 5, 19)])
        count = scope["battery_episodes"]
        self.assertEqual(count([20, 10, 9, 19, 19]), (4, [(2, 5, 9)]))
        self.assertEqual(count([19, 20, 0]), (2, [(1, 1, 19), (3, 3, 0)]))
        self.assertEqual(count([100] * 200), (0, []))
        for levels in ([], [1] * 201, [False], [9.1], [-1], [101]):
            with self.subTest(levels=levels), self.assertRaises(ValueError):
                count(levels)

    def test_alert_order_and_recovery(self):
        with self.assertRaisesRegex(RuntimeError, "Run the alert cell"):
            exec(self.queue, {})
        scope = {}
        with patch("builtins.print") as output, patch("requests.get") as network:
            exec(self.practice, scope)
            exec(self.queue, scope)
            original = [
                ("AMR-02", "low_battery", "warning", 2),
                ("AMR-01", "no_heartbeat", "warning", 6),
                ("AMR-01", "low_battery", "info", 6),
            ]
            self.assertEqual(scope["before"], original)
            self.assertEqual(scope["after"], [("AMR-01", "low_battery", "critical", 0), original[0]])
            output.assert_any_call("Xem lại dòng 1 / Check row 1")
            again = self.queue.replace('prediction = "AMR-01"', 'prediction = "AMR-02"')
            exec(again.replace("new_battery = 9", "new_battery = 45"), scope)
            output.assert_any_call("Đúng / Correct")
            self.assertEqual(scope["before"], original)
            self.assertEqual(scope["after"], original[:1])
            self.assertEqual(scope["fleet_queue"](2, 12)[0][0], "AMR-01")
            with self.assertRaises(ValueError):
                scope["fleet_queue"](0, 101)
            network.assert_not_called()
