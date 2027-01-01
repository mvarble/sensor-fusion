"""Runs the programs behind the book's figures and writes what they return.

Each module in this folder lists its figures in ``FIGURES``, a mapping from a
name to a function of no arguments that returns something JSON can hold.
``python examples/run.py OUT`` writes each to ``OUT/<module>/<name>.json``,
where the site's plots import it from ``$data/<module>/<name>.json``.
``python examples/run.py OUT registration`` runs one module.
"""

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent


def plain(value):
    """Arrays and numpy scalars as lists and floats, rounded for a small file."""
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, (np.floating, float)):
        return round(float(value), 5)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    return value


def main(out, only=None):
    for path in sorted(HERE.glob("*.py")):
        if path.name == "run.py" or (only and path.stem not in only):
            continue
        spec = importlib.util.spec_from_file_location(f"examples.{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, figure in getattr(module, "FIGURES", {}).items():
            start = time.perf_counter()
            target = Path(out) / path.stem / f"{name}.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(plain(figure()), separators=(",", ":")))
            print(f"{target}  ({time.perf_counter() - start:.1f} s)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or None)
