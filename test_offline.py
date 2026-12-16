"""Pipe results to node test_offline.cjs to compare the page with the notebook."""
import contextlib
import io
import json
from pathlib import Path

if __name__ == "__main__":
    notebook = json.loads(Path(__file__).with_name("g1_sampling.ipynb").read_text(encoding="utf8"))
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                exec("".join(cell["source"]), scope)
    trials = {
        f"{step}/{start}": scope["sample"](step, start)
        for step in (50, 100, 200, 400)
        for start in (0, 50)
    }
    results = {
        prior: [scope["ten_second_reading"](delay, prior)[:2] for delay in range(201)]
        for prior in ("standing", "other_mode", "missing")
    }
    print(json.dumps({"trials": trials, "ten": results}))
