"""Compare two folders of result tables: text exactly, numbers within rounding.

Usage: python tests/compare_results.py OLD NEW
"""

import sys
from pathlib import Path

import pandas as pd

old, new = map(Path, sys.argv[1:3])
names = {p.relative_to(old) for p in old.rglob("*.csv")}
assert names and names == {p.relative_to(new) for p in new.rglob("*.csv")}, "different files"
for name in sorted(names):
    a, b = pd.read_csv(old / name), pd.read_csv(new / name)
    # p-values can be tiny, so they are compared in relative terms
    tail = [c for c in a.columns if c == "p"]
    pd.testing.assert_frame_equal(a[tail], b[tail], check_exact=False, rtol=0.02, atol=0)
    rest = [c for c in a.columns if c != "p"]
    pd.testing.assert_frame_equal(a[rest], b[rest], check_exact=False, rtol=0, atol=2e-4)
print(len(names), "tables match")
