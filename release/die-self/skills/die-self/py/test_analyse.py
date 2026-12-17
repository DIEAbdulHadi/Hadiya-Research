#!/usr/bin/env python3
"""Checks that analyse.py matches the C engine exactly on real data, and fails safely on a missing file."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "data", "sp500-monthly.csv")
EXPECT = os.path.join(ROOT, "data", "sp500-monthly-results.txt")
fails = 0


def check(name, ok):
    global fails
    print(("PASS " if ok else "FAIL ") + name)
    fails += 0 if ok else 1


if os.path.exists(DATA) and os.path.exists(EXPECT):
    out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyse.py"), DATA, "10", "12", "120", "12"],
                         capture_output=True, text=True).stdout
    check("Python output matches the C engine on 155 years of monthly S&P 500", out == open(EXPECT).read())
else:
    print("SKIP real-data parity: data/ folder not present")
r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyse.py"), "missing-file-that-does-not-exist.csv"],
                   capture_output=True, text=True)
check("missing data file fails safely with a message", r.returncode == 3 and "nothing analysed" in r.stderr)
print("\nall tests passed" if not fails else "\n%d test(s) failed" % fails)
sys.exit(1 if fails else 0)
