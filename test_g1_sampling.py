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
