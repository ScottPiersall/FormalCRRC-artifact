"""Run run_weng_principle2_comparison.py unchanged, reading Parquet files with pandas.

The original environment had no Parquet engine, so the analysis used its own reader (mini_parquet.py), which needs
extra packages. This launcher supplies a reader with the same interface that uses pandas. Nothing else changes.

Usage (from reproduction/):  python -I original_comparators/endpoint_comparison/run_with_pandas.py artifacts/day3 OUT_DIR
"""
import runpy
import sys
import types
from pathlib import Path

import pandas as pd

reader = types.ModuleType("mini_parquet")
reader.read_parquet = lambda path, columns=None: pd.read_parquet(path, columns=columns)
sys.modules["mini_parquet"] = reader
if len(sys.argv) != 3:
    raise SystemExit(__doc__)
script = Path(__file__).resolve().with_name("run_weng_principle2_comparison.py")
sys.argv[0] = str(script)
runpy.run_path(str(script), run_name="__main__")
