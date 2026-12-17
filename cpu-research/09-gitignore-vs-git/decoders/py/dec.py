# Usage: python3 -I dec.py < cases.jsonl > out.jsonl   (pathspec GitIgnoreSpec; set PATHSPEC_SRC to a checkout to test it instead of lib/)
# A path is ignored if any parent directory is ignored, else if the path itself
# matches (last matching pattern wins). Directories are passed with a trailing "/".
import json, os, sys
sys.path.insert(0, os.environ.get("PATHSPEC_SRC") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from pathspec import GitIgnoreSpec
for line in sys.stdin:
    c = json.loads(line); r = {"id": c["id"]}
    try:
        spec = GitIgnoreSpec.from_lines(c["lines"])
        def ign(p, d): return spec.match_file(p + "/" if d else p)
        out = []
        for e in c["paths"]:
            parts = e["p"].split("/")
            par = any(ign("/".join(parts[:k]), True) for k in range(1, len(parts)))
            out.append(par or ign(e["p"], e["dir"]))
        r["ignored"] = out
    except Exception as ex:
        r["error"] = type(ex).__name__ + ": " + str(ex)[:80]
    sys.stdout.write(json.dumps(r) + "\n")
