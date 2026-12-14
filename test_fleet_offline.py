"""Pipe this reference into node test_fleet_offline.cjs from the lab directory."""
import contextlib
import io
import json
from pathlib import Path

if __name__ == "__main__":
    book = json.loads(Path(__file__).with_name("fleet_trial.ipynb").read_text(encoding="utf8"))
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for cell in book["cells"]:
            if cell["cell_type"] == "code" and "def fleet_" in "".join(cell["source"]):
                exec("".join(cell["source"]), scope)
    print(json.dumps([[age, charge, scope["fleet_queue"](age, charge)]
                      for age in range(11) for charge in range(101)]))
