#!/usr/bin/env python3
# Saidov D.E., IUK6-31. Lab 4, variant 15.
"""Run the supplied tests by comparing whitespace-separated tokens."""
import subprocess
import sys
import tempfile
from pathlib import Path

tests = Path(sys.argv[1]) if len(sys.argv)>1 else Path("tests")
solution = Path(__file__).with_name("solution.py").resolve()
passed = total = 0
with tempfile.TemporaryDirectory() as tmp:
    for folder in ("public","large-public","robustness"):
        files = sorted((tests/folder).glob("*.in"))
        if not files:
            print(f"{folder}: no files")
        for source in files:
            total += 1
            dest = Path(tmp)/"answer.txt"
            if dest.exists():
                dest.unlink()
            try:
                p = subprocess.run([sys.executable,str(solution),str(source),str(dest)],
                                   capture_output=True,timeout=10)
                expected = source.with_suffix(".out")
                ok = p.returncode==0 and dest.is_file()
                if ok and expected.is_file():
                    ok = dest.read_text().split()==expected.read_text().split()
                elif ok:
                    out = dest.read_text().split()
                    ok = bool(out) and out[0] in ("DFS","ERROR")
                print(f"{'PASS' if ok else 'FAIL'} {folder}/{source.name}")
                if not ok and expected.is_file():
                    print(f"Expected: {expected.read_text()[:100]}")
                    print(f"Actual: {dest.read_text()[:100] if dest.exists() else p.stderr[:100]}")
                passed += bool(ok)
            except subprocess.TimeoutExpired:
                print(f"FAIL {folder}/{source.name}: timeout")
print(f"{passed}/{total} passed")
sys.exit(0 if total and passed==total else 1)
