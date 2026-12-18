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
        self.assertEqual(len(cells), 7)
        self.shift = "".join(next(c["source"] for c in cells if c["id"] == "fleet-shift-lab"))
        self.receipt = "".join(next(c["source"] for c in cells if c["id"] == "fleet-receipt-lab"))
        self.samples = "".join(cells[4]["source"])
        self.episodes = "".join(cells[3]["source"])
        self.queue = "".join(cells[2]["source"])
        for cell in cells:
            self.assertEqual(cell["outputs"], [])
        self.practice = "".join(cells[1]["source"])
        self.code = "".join(cells[0]["source"])

    def test_shift_counts_match_independent_send_schedules(self):
        from collections import Counter

        scope = {}
        with patch("builtins.print") as output, patch("socket.socket") as network:
            exec(self.shift, scope)
            load = scope["shift_load"]
            network.assert_not_called()
        lines = [call.args[0] for call in output.call_args_list if call.args]
        self.assertIn("36,000", lines[1])
        self.assertIn("75 robot", lines[-2])
        self.assertIn("75 robots", lines[-1])
        self.assertEqual(load(75, 8, 60), (480, 36000, 2))
        self.assertEqual(load(75, 8, 30), (960, 72000, 3))
        for seconds in (5, 15, 30, 60, 120):
            for robots in (1, seconds - 1, seconds, seconds + 1, 2 * seconds):
                counts = Counter(t for i in range(robots) for t in range(i % seconds, 3600, seconds))
                self.assertEqual(load(robots, 1, seconds),
                                 (len(range(0, 3600, seconds)), sum(counts.values()), max(counts.values())))
        self.assertEqual(load(1, 24, 120), (720, 720, 1))
        for args in [(False, 8, 60), (0, 8, 60), (1.5, 8, 60), (10, 25, 60), (10, 0, 60),
                     (10, True, 60), (10, 8, 0), (10, 8, 45), (10, 8, 60.0)]:
            with self.assertRaises(ValueError):
                load(*args)

    def test_fastest_interval_respects_inclusive_limits(self):
        scope = {}
        with patch("builtins.print"):
            exec(self.shift, scope)
        compare = scope["compare_intervals"]
        for robots in (1, 30, 75, 121):
            for hours in (1, 8, 24):
                for cap in (0, 17999, 18000, 35999, 36000, 40000, 71999, 72000):
                    rows, best = compare(robots, hours, cap)
                    self.assertEqual([row[0] for row in rows], [5, 15, 30, 60, 120])
                    for period, total, peak, margin in rows:
                        self.assertEqual(total, robots * len(range(0, hours * 3600, period)))
                        self.assertEqual(margin, cap - total)
                        self.assertEqual(peak, len(range(0, robots, period)))
                    eligible = [row for row in rows if row[1] <= cap]
                    self.assertEqual(best, min(eligible, default=None))
        for bad in (-1, True, 1.5, "40000"):
            with self.assertRaises(ValueError):
                compare(75, 8, bad)

    def test_shift_gap_and_budget_must_both_fit(self):
        scope = {}
        with patch("builtins.print"):
            exec(self.shift, scope)
        compare = scope["compare_intervals"]
        for gap in range(5, 121):
            for budget in (0, 18000, 40000, 71999, 72000, 144000, 432000):
                rows, choice = compare(75, 8, budget, gap)
                self.assertEqual(len(rows), 5)
                possible = [period for period in (5, 15, 30, 60, 120)
                            if period <= gap and 75 * 8 * 3600 <= budget * period]
                self.assertEqual(choice and choice[0], min(possible, default=None))
        for gap in (4, 121, True, 30.0, "60", None):
            with self.assertRaises(ValueError):
                compare(75, 8, 40000, gap)

    def test_gap_conflict_reports_shortfall_without_quote(self):
        for gap, minimum, extra in [(30, "72,000", "32,000"), (29, "144,000", "104,000")]:
            with patch("builtins.print") as output, patch("socket.socket") as network:
                exec(self.shift.replace("max_gap_s = 120", f"max_gap_s = {gap}"), {})
                network.assert_not_called()
            lines = [call.args[0] for call in output.call_args_list if call.args]
            self.assertIn(f"Minimum sends: {minimum}", lines[-1])
            self.assertIn(f"Extra sends needed: {extra}", lines[-1])
            self.assertFalse(any("Xin báo giá" in line or "Please quote" in line for line in lines))

    def test_quote_uses_fastest_or_is_withheld(self):
        for limit, period, total in [(432000, 5, "432,000"), (144000, 15, "144,000"),
                                     (72000, 30, "72,000"), (36000, 60, "36,000"),
                                     (35999, 120, "18,000"), (17999, None, None)]:
            with patch("builtins.print") as output, patch("socket.socket") as network:
                exec(self.shift.replace("send_limit = 40000", f"send_limit = {limit}"), {})
                network.assert_not_called()
            lines = [call.args[0] for call in output.call_args_list if call.args]
            if period is None:
                self.assertIn("None fit", lines[-1])
                self.assertFalse(any("Xin báo giá" in line or "Please quote" in line for line in lines))
            else:
                self.assertIn(f"{period} giây", lines[-2])
                self.assertIn(f"{period} seconds", lines[-1])
                for line in lines[-2:]:
                    self.assertIn(total, line)

    def test_lowest_tier_then_fastest_eligible_interval(self):
        scope = {}
        with patch("builtins.print"):
            exec(self.shift, scope)
        for count in (1, 3, 4, 25, 26, 100, 101):
            for gap in (5, 14, 15, 29, 30, 59, 60, 119, 120):
                for budget in (0, 1000, 3000, 40000, 1000000):
                    rows, _ = scope["compare_intervals"](count, 8, budget, gap)
                    result = scope["lowest_tier"](count, list(reversed(rows)), gap)
                    eligible = [s for s in (5, 15, 30, 60, 120)
                                if s <= gap and budget * s >= 28800 * count]
                    if not eligible:
                        self.assertIsNone(result)
                        continue
                    if count <= 3 and gap >= 60:
                        tier, minimum = "Free", 60
                    elif count <= 25 and gap >= 15:
                        tier, minimum = "Pro", 15
                    elif count <= 100:
                        tier, minimum = "Business", 5
                    else:
                        tier, minimum = "Tùy chỉnh / Custom", 5
                    self.assertEqual(result[0], min(s for s in eligible if s >= minimum))
                    self.assertEqual(scope["tier_name"](count, result[0]), tier)

    def test_preference_changes_draft_and_free_has_no_quote(self):
        scope = {}
        for count, speed, selected in [
            (3, True, "30 s · 2,880 · Pro"), (3, False, "60 s · 1,440 · Free"),
            (4, True, "5 s · 23,040 · Business"), (4, False, "15 s · 7,680 · Pro"),
        ]:
            budget = 3000 if count == 3 else 40000
            code = self.shift.replace("robot_count = 75", f"robot_count = {count}").replace(
                "send_limit = 40000", f"send_limit = {budget}").replace(
                "prefer_speed = False", f"prefer_speed = {speed}")
            with patch("builtins.print") as output, patch("socket.socket") as network:
                exec(code, scope)
                network.assert_not_called()
            lines = [call.args[0] for call in output.call_args_list if call.args]
            self.assertIn("Đang chọn / Selected: " + selected, lines)
            quotes = [line for line in lines if line.startswith(("Xin báo giá", "Please quote"))]
            if selected.endswith("Free"):
                self.assertFalse(quotes)
                self.assertIn("Set up one test robot", lines[-1])
            else:
                self.assertEqual(len(quotes), 2)
                self.assertIn(selected.split()[0] + " seconds", quotes[-1])
                self.assertTrue(all(selected.split()[3] in line for line in quotes))
        with patch("builtins.print"):
            exec(self.shift.replace("send_limit = 40000", "send_limit = 0"), scope)
        self.assertIsNone(scope["plan"])
        self.assertIsNone(scope["interval"])

    def test_shift_arrival_deadline_includes_the_next_send(self):
        scope = {}
        with patch("builtins.print"):
            exec(self.shift, scope)
        limit = scope["interval_limit"]
        for missed in range(11):
            for delay in range(61):
                for max_gap in (5, 30, 59, 60, 120):
                    bound = limit(max_gap, missed, delay)
                    for period in (5, 15, 30, 60, 120):
                        scheduled = list(range(period, period * (missed + 4), period))
                        arrivals = scheduled[missed:]
                        arrivals[0] += delay
                        next_receipt = sorted(arrivals)[0]
                        self.assertEqual(scope["arrival_gap"](period, missed, delay), next_receipt)
                        self.assertEqual(period <= bound, period <= max_gap and next_receipt <= 300)
        for args in [(121, 0, 0), (120, False, 1), (60, -1, 0), (60, 11, 0),
                     (60, 4, 0.5), (60, 4, 61), (60, 4, -1), (60, 4, True)]:
            with self.assertRaises(ValueError):
                limit(*args)

    def test_later_report_can_arrive_first_without_extra_sends(self):
        code = self.shift.replace("robot_count = 75", "robot_count = 3").replace(
            "send_limit = 40000", "send_limit = 3000").replace("missed_reports = 0", "missed_reports = 8")
        for delay in (29, 30, 31, 60):
            scope = {}
            with patch("builtins.print") as output:
                exec(code.replace("extra_delay_s = 0", f"extra_delay_s = {delay}"), scope)
            text = " ".join(str(call.args[0]) for call in output.call_args_list if call.args)
            self.assertEqual((scope["plan"], scope["interval"], scope["volume"]), ("Pro", 30, 2880))
            self.assertEqual(scope["headroom"], int(delay == 29))
            self.assertEqual("following send arrives first at 300 s" in text, delay > 30)
            self.assertIn("Please quote", text)
            self.assertNotIn("Extra sends needed", text)

    def test_one_second_changes_tier_or_withholds_the_quote(self):
        scenario = self.shift.replace("robot_count = 75", "robot_count = 3").replace(
            "missed_reports = 0", "missed_reports = 4")
        for delay, budget, plan in [(0, 3000, "Free"), (1, 3000, "Pro"), (1, 2880, "Pro"), (1, 2879, None)]:
            code = scenario.replace("send_limit = 40000", f"send_limit = {budget}").replace(
                "extra_delay_s = 0", f"extra_delay_s = {delay}")
            scope = {}
            with patch("builtins.print") as output, patch("socket.socket") as network:
                exec(code, scope)
                network.assert_not_called()
            lines = [call.args[0] for call in output.call_args_list if call.args]
            self.assertEqual(scope["plan"], plan)
            self.assertEqual(any("no margin" in line for line in lines), delay == 0)
            quotes = [line for line in lines if line.startswith(("Xin báo giá", "Please quote"))]
            if plan == "Pro":
                self.assertEqual(scope["interval"], 30)
                self.assertEqual(len(quotes), 2)
                self.assertIn("mất 4 lượt liên tiếp", quotes[0])
                self.assertIn("extra delay of 1 s", quotes[1])
            else:
                self.assertFalse(quotes)
            if not plan:
                self.assertIn("Extra sends needed: 1", lines[-1])

    def test_shift_handoff(self):
        cells = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text())["cells"]
        text = {c["id"]: "".join(c["source"]) for c in cells}
        for prefix in ("", "/en"):
            url = f"(https://app.vnrobo.com{prefix}{'' if prefix else '/'}#pricing)"
            self.assertIn(url, text["fleet-shift-result"])
            self.assertIn(f"(https://app.vnrobo.com{prefix}/onboarding/robot)", text["fleet-shift-result"])
            self.assertIn(url, Path(__file__).with_name("README.md").read_text())
            self.assertIn(f"(https://vnrobo.com{prefix}/contact?interest=fleet-quote#name)", text["fleet-shift-result"])
            self.assertIn(f"(https://app.vnrobo.com{prefix}/onboarding/robot)", text["fleet-connect"])
        self.assertIn("fleet-shift", text)
        self.assertEqual(Path(__file__).with_name("README.md").read_text().count("#scrollTo=fleet-shift)"), 2)

    def test_timeout_does_not_tell_the_sender_if_the_write_landed(self):
        scope = {}
        with patch("builtins.print"), patch("socket.socket") as network:
            exec(self.receipt, scope)
            trace = scope["trace_ping"]
            for scenario, first, stored in [
                ("lost_reply", "timeout", ["09:00"]), ("lost_request", "timeout", []),
                ("confirmed", "confirmed", ["09:00"]),
            ]:
                self.assertEqual(trace(scenario, "check"), (first, stored))
                self.assertEqual(trace(scenario, "retry"), (first, stored + ["09:01"]))
            for args in [("other", "check"), ("confirmed", "other")]:
                with self.assertRaises(ValueError):
                    trace(*args)
            network.assert_not_called()

    def test_connect_from_own_terminal(self):
        cells = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text())["cells"]
        text = {c["id"]: "".join(c["source"]) for c in cells}
        self.assertEqual(text["fleet-chart"].count("/releases/tag/fleet-battery-v4)"), 2)
        for page in ["README.md", "BAT-DAU.md"]:
            self.assertIn("https://github.com/VnRobo/vnrobo-agent/blob/main/" + page, text["fleet-connect"])
        self.assertIn("Không nhập token vào Colab", text["fleet-connect"])
        self.assertIn("Never enter a token in Colab", text["fleet-connect"])

    def test_sample_lab_runs_alone_and_counts_received_reports(self):
        for middle, expected in [("missing", (2, 2, 100)), ("offline", (3, 2, 67)),
                                 ("error", (3, 2, 67)), ("online", (3, 3, 100))]:
            for battery, mean in [("missing", 60), ("0", 30), ("45", 53)]:
                with self.subTest(middle=middle, battery=battery):
                    cell = self.samples.replace('middle = "missing"', f'middle = "{middle}"')
                    cell = cell.replace('last_battery = "missing"', f'last_battery = "{battery}"')
                    scope = {}
                    with patch("builtins.print") as output, patch("requests.get") as network:
                        exec(cell, scope)
                        network.assert_not_called()
                    total, online, share = expected
                    output.assert_any_call(f"Mẫu online / Online samples: {online}/{total} ({share}%)")
                    output.assert_any_call(f"Pin trung bình / Mean battery: {mean}%")
                    self.assertEqual(scope["sample_stats"](scope["slots"]), (*expected, mean))

    def test_no_samples_and_no_levels(self):
        scope = {}
        with patch("builtins.print"):
            exec(self.samples, scope)
        stats = scope["sample_stats"]
        self.assertEqual(stats([None] * 3), (0, 0, None, None))
        self.assertEqual(stats([None, ("offline", None)]), (1, 0, 0, None))
        self.assertEqual(stats([("online", 0)]), (1, 1, 100, 0))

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

    def test_sample_links_match_the_validated_sliders(self):
        rich = MagicMock()
        rich.Markdown.side_effect = str
        with patch.dict("sys.modules", {"IPython.display": rich}), patch("builtins.print"), \
                patch("socket.socket") as network:
            for minutes, battery in [(6, 9), (0, 0), (10, 100), (5, 20)]:
                with self.subTest(minutes=minutes, battery=battery):
                    rich.reset_mock()
                    code = self.practice.replace("minutes = 6", f"minutes = {minutes}")
                    exec(code.replace("battery = 9", f"battery = {battery}"), {})
                    rich.display.assert_called_once()
                    links = rich.display.call_args.args[0]
                    suffix = f"#fleet-sample/{battery}/{minutes}"
                    self.assertIn(f"](https://app.vnrobo.com/{suffix})", links)
                    self.assertIn(f"](https://app.vnrobo.com/en{suffix})", links)
            for original, invalid in [("minutes = 6", "minutes = 11"), ("battery = 9", "battery = False"),
                                      ("battery = 9", "battery = '9/1'")]:
                rich.reset_mock()
                with self.assertRaises(ValueError):
                    exec(self.practice.replace(original, invalid), {})
                rich.display.assert_not_called()
            network.assert_not_called()

    def test_offline_replay_from_validated_reading(self):
        book = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text())
        intro = "".join(book["cells"][0]["source"])
        download = "https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-triage-v2/fleet-triage.html"
        self.assertEqual(intro.count(f"]({download})"), 2)
        self.assertNotIn("fleet-triage-v1", intro)
        with patch.dict("sys.modules", {"IPython.display": None}), patch("builtins.print") as out, \
                patch("socket.socket") as network, patch("subprocess.run") as run:
            for minutes, battery in ((6, 9), (5, 9), (0, 0), (10, 100)):
                out.reset_mock()
                code = self.practice.replace("minutes = 6", f"minutes = {minutes}")
                exec(code.replace("battery = 9", f"battery = {battery}"), {})
                commands = [call.args[0] for call in out.call_args_list if " -I first_ping.py" in call.args[0]]
                args = f"-I first_ping.py --preview {battery} --age-minutes {minutes}"
                self.assertEqual(commands, [f"py -3 {args}", f"python3 {args}"])
            out.reset_mock()
            with self.assertRaises(ValueError):
                exec(self.practice.replace("battery = 9", "battery = '1 --battery'"), {})
            out.assert_not_called()
            network.assert_not_called()
            run.assert_not_called()

    def test_sample_alerts(self):
        scope = {}
        with patch.dict("sys.modules", {"IPython.display": None}), patch("builtins.print") as output:
            exec(self.practice, scope)
        sample = scope["fleet_sample"]
        missing = ("no_heartbeat", "warning")
        history = ("low_battery", "info")
        self.assertEqual(scope["alerts"], [missing, history])
        output.assert_called_with("VI · https://app.vnrobo.com/#fleet-sample/9/6\n"
                                  "EN · https://app.vnrobo.com/en#fleet-sample/9/6")
        self.assertEqual(sample(5, 9), [("low_battery", "critical")])
        self.assertEqual(sample(5, 10), [("low_battery", "warning")])
        self.assertEqual(sample(0, 19), [("low_battery", "warning")])
        self.assertEqual(sample(0, 20), [])
        self.assertEqual(sample(6, 20), [missing])
        self.assertEqual(sample(10, 0), [missing, history])
        for values in [(-1, 0), (11, 50), (0, -1), (0, 101), (0.5, 1), (0, True)]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                sample(*values)

    def test_csv_download_matches_validated_readings(self):
        import base64
        import re

        rich = MagicMock()
        rich.HTML.side_effect = str
        scope = {}
        with patch.dict("sys.modules", {"IPython.display": rich}), patch("builtins.print"), \
                patch("socket.socket") as network:
            exec(self.practice, scope)
            for levels in ([20, 10, 9, 45, 19], [0], [100] * 200):
                rich.reset_mock()
                exec(self.episodes.replace("[20, 10, 9, 45, 19]", repr(levels)), scope)
                rich.display.assert_called_once()
                anchor = rich.display.call_args.args[0]
                match = re.fullmatch(r'<a download="battery.csv" href="data:text/csv;base64,([^"]+)">[^<]+</a>', anchor)
                self.assertIsNotNone(match)
                expected = "batteryLevel\n" + "".join(f"{value}\n" for value in levels)
                self.assertEqual(base64.b64decode(match[1], validate=True), expected.encode())
            rich.reset_mock()
            with self.assertRaises(ValueError):
                exec(self.episodes.replace("[20, 10, 9, 45, 19]", "[9, 101]"), scope)
            rich.display.assert_not_called()
            network.assert_not_called()

    def test_trial_threshold_does_not_change_fleet_or_csv(self):
        for threshold, expected in [(15, (2, 1, 2)), (25, (4, 2, 1)), (30, (4, 2, 1))]:
            with self.subTest(threshold=threshold), patch.dict("sys.modules", {"IPython.display": None}), \
                    patch("builtins.print") as output, patch("socket.socket") as network:
                scope = {}
                exec(self.practice, scope)
                exec(self.episodes.replace("trial_limit = 25", f"trial_limit = {threshold}"), scope)
                self.assertEqual(scope["fleet_summary"], (3, 2, 2))
                self.assertEqual(scope["trial_summary"], expected)
                self.assertEqual(scope["fleet_sample"](0, 20), [])
                self.assertEqual(scope["fleet_sample"](0, 9), [("low_battery", "critical")])
                output.assert_any_call("batteryLevel", 20, 10, 9, 45, 19, sep="\n")
                network.assert_not_called()

    def test_trial_boundary_recovery_and_missing_first_alert(self):
        scope = {}
        with patch.dict("sys.modules", {"IPython.display": None}), patch("builtins.print") as out:
            exec(self.practice, scope)
            exec(self.episodes.replace("[20, 10, 9, 45, 19]", "[30, 100]"), scope)
            self.assertEqual(scope["trial_summary"], (0, 0, None))
            self.assertIn("—", str(out.call_args_list))
        count = scope["battery_episodes"]
        self.assertEqual(count([25, 24, 25, 23], 25), (2, [(2, 2, 24), (4, 4, 23)]))
        self.assertEqual(count([19, 20, 19], 25), (3, [(1, 3, 19)]))
        self.assertEqual(count([29] * 200, 30), (200, [(1, 200, 29)]))
        for limit in [True, 25.0, "25", 0, 24, 31]:
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                count([20], limit)
        for invalid in [True, 9.5, -1, 101]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                count([invalid], 15)

    def test_battery_episodes_and_csv(self):
        scope = {}
        with self.assertRaisesRegex(RuntimeError, "Run the alert cell"):
            exec(self.episodes, scope)
        with patch.dict("sys.modules", {"IPython.display": None}), patch("builtins.print") as output, \
                patch("requests.get") as network:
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
