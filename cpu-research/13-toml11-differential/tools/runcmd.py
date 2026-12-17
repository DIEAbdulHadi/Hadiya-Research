# Run a one-file toml-test decoder (TOML on stdin, tagged JSON on stdout, non-zero exit on error) over a list of
# paths, 8 at a time, and print one JSON line per path in the batch format of the other decoders.
# Usage: runcmd.py DECODER < list-of-paths
import sys, json, subprocess, concurrent.futures as cf
cmd = sys.argv[1:]
paths = [p for p in sys.stdin.read().split("\n") if p]
def one(p):
    rec = {"f": p}
    try:
        r = subprocess.run(cmd, stdin=open(p, "rb"), capture_output=True, timeout=10)
        if r.returncode == 0:
            rec["ok"] = True; rec["v"] = json.loads(r.stdout)
        else:
            rec["ok"] = False; rec["e"] = r.stderr.decode("utf-8", "replace")[:300]
            if r.returncode < 0: rec["panic"] = True; rec["e"] = f"CRASH signal {-r.returncode}"
    except subprocess.TimeoutExpired: rec["ok"] = False; rec["e"] = "CRASH timeout"; rec["panic"] = True
    except ValueError as e: rec["ok"] = False; rec["e"] = "CRASH bad JSON output: " + str(e)[:100]; rec["panic"] = True
    return rec
with cf.ThreadPoolExecutor(8) as ex:
    for rec in ex.map(one, paths): print(json.dumps(rec), flush=True)
