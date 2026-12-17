# Ground truth from git itself. Builds each case's tree on disk, writes its
# .gitignore, and asks `git check-ignore --no-index -v -n` about every path.
# Usage: python3 -I gitref.py cases.jsonl workdir > ref.jsonl
import json, os, shutil, subprocess, sys
GIT = os.environ.get("GIT", "git")  # which git binary is the reference
cases = [json.loads(l) for l in open(sys.argv[1])]
root = os.path.abspath(sys.argv[2]); shutil.rmtree(root, ignore_errors=True); os.makedirs(root)
subprocess.run([GIT, "init", "-q", root], check=True)
subprocess.run([GIT, "-C", root, "config", "core.excludesFile", "/dev/null"], check=True)
queries = []
for c in cases:
    base = os.path.join(root, "c%d" % c["id"]); os.makedirs(base)
    with open(os.path.join(base, ".gitignore"), "w") as f:
        f.write("".join(l + "\n" for l in c["lines"]))
    for e in c["paths"]:
        full = os.path.join(base, e["p"])
        if e["dir"]: os.makedirs(full, exist_ok=True)
        else:
            os.makedirs(os.path.dirname(full), exist_ok=True); open(full, "w").close()
    for k, e in enumerate(c["paths"]):
        queries.append((c["id"], k, "c%d/%s" % (c["id"], e["p"])))
# -z: NUL-separated input and output, so names with spaces or quotes are exact.
inp = "".join(q[2] + "\0" for q in queries)
out = subprocess.run([GIT, "-C", root, "check-ignore", "--no-index", "--stdin", "-v", "-n", "-z"],
                     input=inp.encode(), capture_output=True)
if out.returncode not in (0, 1): sys.exit(out.stderr.decode())
f = out.stdout.decode().split("\0")
res = {}
for j, q in enumerate(queries):
    source, line, pat, path = f[4*j:4*j+4]
    assert path == q[2], (path, q[2])
    res.setdefault(q[0], []).append(bool(pat) and not pat.startswith("!"))
for c in cases:
    sys.stdout.write(json.dumps({"id": c["id"], "ignored": res.get(c["id"], [])}) + "\n")
