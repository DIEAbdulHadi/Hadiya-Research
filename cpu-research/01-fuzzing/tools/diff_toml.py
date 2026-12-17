# Differential check: tomlc99 (via its toml_json tool) vs Python's tomllib,
# which follows TOML 1.0. Reports files one accepts and the other rejects,
# and files where both accept but the decoded values differ.
import sys, os, json, subprocess, tomllib, math, datetime
tool, corpus = sys.argv[1], sys.argv[2]
def norm_py(v):
    if isinstance(v, dict): return {k: norm_py(x) for k, x in v.items()}
    if isinstance(v, list): return [norm_py(x) for x in v]
    if isinstance(v, bool): return ("bool", v)
    if isinstance(v, int): return ("int", v)
    if isinstance(v, float): return ("float", "nan" if math.isnan(v) else v)
    if isinstance(v, str): return ("str", v)
    return ("time", None)
def norm_c(v):
    if isinstance(v, list): return [norm_c(x) for x in v]
    if isinstance(v, dict) and set(v) == {"type", "value"} and isinstance(v["value"], str):
        t, s = v["type"], v["value"]
        if t == "integer": return ("int", int(s))
        if t == "float":
            f = float(s.replace("_", "")) if s not in ("nan","+nan","-nan") else float("nan")
            return ("float", "nan" if math.isnan(f) else f)
        if t == "bool": return ("bool", s == "true")
        if t == "string": return ("str", s)
        return ("time", None)
    if isinstance(v, dict): return {k: norm_c(x) for k, x in v.items()}
    return v
acc_c_only, acc_py_only, value_diff, n = [], [], [], 0
for f in sorted(os.listdir(corpus)):
    data = open(os.path.join(corpus, f), "rb").read()
    if b"\0" in data: continue
    n += 1
    try: py = tomllib.loads(data.decode("utf-8")); okp = True
    except Exception: okp = False
    r = subprocess.run([tool], input=data, capture_output=True, timeout=10)
    okc = r.returncode == 0
    if okc:
        try: cj = json.loads(r.stdout)
        except Exception: okc = False
    if okc and not okp: acc_c_only.append(f)
    elif okp and not okc: acc_py_only.append(f)
    elif okc and okp and norm_c(cj) != norm_py(py): value_diff.append(f)
print(f"files {n}  tomlc99-only-accepts {len(acc_c_only)}  tomllib-only-accepts {len(acc_py_only)}  value-differs {len(value_diff)}")
json.dump({"c_only": acc_c_only, "py_only": acc_py_only, "value_diff": value_diff}, open("diff_toml_result.json", "w"))
