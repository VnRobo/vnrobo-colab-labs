"""Execute the learner cells as shipped, with no notebook service."""
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path


NOTEBOOK = json.loads(Path(__file__).with_name("g1_sampling.ipynb").read_text(encoding="utf-8"))


class SamplingExercise(unittest.TestCase):
    def setUp(self):
        self.scope = {}
        output = io.StringIO()
        with redirect_stdout(output):
            for cell in NOTEBOOK["cells"]:
                if cell["cell_type"] == "code":
                    self.assertEqual(cell["outputs"], [])
                    self.assertIsNone(cell["execution_count"])
                    exec("".join(cell["source"]), self.scope)
                    if cell["id"] == "check":
                        self.output = output.getvalue()

    def test_matching_endpoints_hide_both_extremes(self):
        a, b = self.scope["a"], self.scope["b"]
        self.assertEqual(sorted(a), list(range(0, 801, 50)))
        self.assertEqual(a.keys(), b.keys())
        self.assertEqual(set(a.values()), {700})
        self.assertEqual((b[0], b[800]), (700, 700))
        self.assertEqual((min(b.values()), max(b.values())), (680, 720))
        self.assertEqual(self.scope["peak_mm"]([(0, -20), (50, 10)]), 20)

    def test_all_dropdown_pairs(self):
        for interval, peaks in [(50, (20, 20)), (100, (20, 10)), (200, (0, 10)), (400, (0, 10))]:
            for start, peak in zip((0, 50), peaks):
                with self.subTest(interval=interval, start=start):
                    rows = self.scope["sample"](interval, start)
                    self.assertEqual([t for t, _ in rows], list(range(start, 801, interval)))
                    self.assertEqual(self.scope["peak_mm"](rows), peak)
        self.assertEqual(self.scope["observed"], [(t, 0) for t in range(0, 801, 200)])
        self.assertEqual([line.split() for line in self.output.splitlines()[-4:]], [
            ["200", "ms", "0", "ms", "5", "0"],
            ["100", "ms", "0", "ms", "9", "20"],
            ["100", "ms", "50", "ms", "8", "10"],
            ["50", "ms", "0", "ms", "17", "20"],
        ])

    def test_invalid_settings(self):
        for interval, start in [(0, 0), (25, 0), ("100", 0), (100, 10), (50, False)]:
            with self.assertRaises(ValueError):
                self.scope["sample"](interval, start)

    def test_fresh_runtime_and_prediction_feedback(self):
        cells = {cell["id"]: "".join(cell["source"]) for cell in NOTEBOOK["cells"]}
        for t in (0, 800):
            self.assertIn(f"| {t} | 700 | 700 |", cells["start"])
        for interval in (50, 100, 200, 400):
            for start in (0, 50):
                rows = self.scope["sample"](interval, start)
                peak = max(abs(delta) for _, delta in rows)
                first = next(t for t, delta in rows if abs(delta) == peak)
                for guess in (-1, 0, 10, 20):
                    with self.subTest(interval=interval, start=start, guess=guess):
                        code = cells["sample"].replace("interval_ms = 200", f"interval_ms = {interval}")
                        code = code.replace("start_ms = 0", f"start_ms = {start}")
                        code = code.replace("prediction_mm = -1", f"prediction_mm = {guess}")
                        output = io.StringIO()
                        with redirect_stdout(output):
                            exec(code, {})
                        text = output.getvalue()
                        self.assertIn(f"Measured peak: {peak} mm", text)
                        if peak:
                            self.assertIn(f"First peak: {first} ms", text)
                        else:
                            self.assertIn("All samples read 700 mm", text)
                        self.assertEqual("Correct!" in text, guess == peak)
                        self.assertEqual("Too low" in text, 0 <= guess < peak)
                        self.assertEqual("Too high" in text, guess > peak)

    def test_comparison_after_runtime_reset(self):
        code = next(cell["source"] for cell in NOTEBOOK["cells"] if cell["id"] == "check")
        output = io.StringIO()
        with redirect_stdout(output):
            exec("".join(code), {})
        self.assertIn("chạy ô 2", output.getvalue())
        self.assertIn("Run the sampling cell", output.getvalue())

    def test_sampling_form_opens_without_side_by_side_code(self):
        cell = next(c for c in NOTEBOOK["cells"] if c["id"] == "sample")
        self.assertEqual(cell["metadata"]["cellView"], "form")
        fields = [line.split()[0] for line in cell["source"] if "# @param" in line]
        self.assertEqual(fields, ["interval_ms", "start_ms", "prediction_mm"])

    def test_preview_limits_without_running_synthetic_cells(self):
        cell = next(c for c in NOTEBOOK["cells"] if c["id"] == "g1-limit-lab")
        self.assertEqual(cell["metadata"]["cellView"], "form")
        code = "".join(cell["source"])
        scope = {}
        with redirect_stdout(io.StringIO()):
            exec(code, scope)
        self.assertEqual(scope["g1_checkpoints"], (
            ("Ngồi thấp / Squat", 4.46, 350, 352), ("Đứng / Stand", 21.15, 750, 779),
        ))
        self.assertEqual((scope["passed_count"], scope["mean_error_mm"]), (1, 15.5))
        for limit in range(41):
            for guess in range(3):
                output = io.StringIO()
                with redirect_stdout(output):
                    result = scope["check_heights"](limit, guess)
                expected = 0 if limit < 2 else 1 if limit < 29 else 2
                self.assertEqual(result, (expected, 15.5))
                self.assertEqual("Correct!" in output.getvalue(), guess == expected)
                self.assertEqual("The mean passes" in output.getvalue(), 16 <= limit < 29)
        for args in [(False, 0), (-1, 2), (41, 1), (1.5, 1), (16, 3), (10, True)]:
            with self.assertRaises(ValueError):
                scope["check_heights"](*args)

    def test_ten_second_form_in_fresh_runtime(self):
        cell = next(c for c in NOTEBOOK["cells"] if c["id"] == "g1-ten-lab")
        self.assertEqual(cell["metadata"]["cellView"], "form")
        code = "".join(cell["source"])
        for delay, prior, guess, expected, height in [
            (0, "missing", "measured", "measured", "h = 0.720 m"),
            (50, "standing", "estimated", "estimated", "h ≈ 0.700 m"),
            (150, "standing", "measured", "estimated", "h ≈ 0.690 m"),
            (151, "standing", "estimated", "unavailable", None),
            (1, "other_mode", "unavailable", "unavailable", None),
            (10, "missing", "measured", "unavailable", None),
        ]:
            edited = code.replace("after_ms = 150", f"after_ms = {delay}")
            edited = edited.replace('previous = "standing"', f'previous = "{prior}"')
            edited = edited.replace('prediction = "measured"', f'prediction = "{guess}"')
            output = io.StringIO()
            with redirect_stdout(output):
                exec(edited, {})
            text = output.getvalue()
            self.assertIn("Result: " + expected, text)
            self.assertEqual("Correct!" in text, guess == expected)
            if height is None:
                self.assertNotIn("10 s →", text)
            else:
                self.assertIn(height, text)

    def test_ten_second_interpolation_boundaries(self):
        reading = self.scope["ten_second_reading"]
        for delay in range(201):
            for prior in ("standing", "other_mode", "missing"):
                kind, height, _ = reading(delay, prior)
                if delay == 0:
                    self.assertEqual((kind, height), ("measured", 720))
                elif delay <= 150 and prior == "standing":
                    self.assertEqual(kind, "estimated")
                    self.assertAlmostEqual(height, (680 * delay + 720 * 50) / (delay + 50))
                else:
                    self.assertEqual((kind, height), ("unavailable", None))
        for invalid in (True, -1, 201, 1.5, "0"):
            with self.assertRaises(ValueError):
                reading(invalid, "standing")
        with self.assertRaises(ValueError):
            reading(0, "unknown")

    def test_ten_second_lab_links(self):
        cells = {c["id"]: c for c in NOTEBOOK["cells"]}
        self.assertEqual(cells["g1-ten"]["metadata"]["id"], "g1-ten")
        self.assertEqual(Path(__file__).with_name("README.md").read_text().count("#scrollTo=g1-ten)"), 2)
        for prefix in ("", "/en"):
            self.assertIn(f"](https://app.vnrobo.com{prefix}/lab-preview?preview_from=colab-g1-ten#lab-preview-next)",
                          "".join(cells["g1-ten-result"]["source"]))
