# Next 3 run times for each case (cases.jl on stdin) with croniter or cronsim. Usage: dec.py croniter|cronsim
import sys, json, datetime as dt, os
which = sys.argv[1]
if os.environ.get("CRON_SRC"): sys.path.insert(0, os.environ["CRON_SRC"])
if which == "croniter": from croniter import croniter
else: from cronsim import CronSim
def iso(x): return x.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
for i, line in enumerate(sys.stdin):
    c = json.loads(line); start = dt.datetime.fromisoformat(c["start"].replace("Z", "+00:00"))
    try:
        if which == "croniter":
            it = croniter(c["e"], start); v = [iso(it.get_next(dt.datetime)) for _ in range(3)]
        else:
            it = CronSim(c["e"], start); v = [iso(next(it)) for _ in range(3)]
        rec = {"i": i, "ok": True, "v": v}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(rec), flush=True)
