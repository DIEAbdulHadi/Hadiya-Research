# Run test_* functions of the given test files with the pytest stand-in. Usage: run_tests.py SRC_DIR TEST_FILE...
import sys, os, importlib.util, itertools, traceback
src = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, src)
import pytest
passed = failed = skipped = 0; fails = []
for path in sys.argv[2:]:
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path); mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path))); spec.loader.exec_module(mod)
    for name in dir(mod):
        f = getattr(mod, name)
        if not name.startswith("test_") or not callable(f): continue
        if getattr(f, "_skip", False): skipped += 1; continue
        cases = [{}]
        for names, values in getattr(f, "_params", []):
            new = []
            for c in cases:
                for v in values:
                    v = v if len(names) > 1 else (v,)
                    new.append({**c, **dict(zip(names, v))})
            cases = new
        for c in cases:
            try: f(**c); passed += 1
            except pytest._Skip: skipped += 1
            except pytest._XFail: skipped += 1
            except Exception as e:
                if getattr(f, "_xfail", False): skipped += 1; continue
                failed += 1; fails.append(f"{os.path.basename(path)}::{name}{c and repr(c)[:80] or ''}: {type(e).__name__}: {str(e)[:120]}")
print(f"{passed} passed, {failed} failed, {skipped} skipped or xfail")
for x in fails: print("  FAIL", x)
