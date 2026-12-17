# YAML decoder for differential testing (Python: ruamel.yaml in YAML 1.2 mode, PyYAML pure, or PyYAML on libyaml).
# Reads file paths on stdin, writes one JSON line per file.
import sys, json
which = sys.argv[1]
def norm(v):
    if isinstance(v, dict): return {"map": [[norm(k), norm(x)] for k, x in v.items()]}
    if isinstance(v, (list, tuple)): return [norm(x) for x in v]
    if isinstance(v, str): return v
    return "!" + type(v).__name__ + ":" + str(v)
if which == "ruamel":
    from ruamel.yaml import YAML
    y = YAML(typ="safe", pure=True)
    load_all = lambda s: list(y.load_all(s))
elif which == "libyaml":
    import yaml
    load_all = lambda s: list(yaml.load_all(s, Loader=yaml.CSafeLoader))
else:
    import yaml
    load_all = lambda s: list(yaml.safe_load_all(s))
for path in sys.stdin.read().split("\n"):
    if not path: continue
    rec = {"f": path}
    try:
        s = open(path, encoding="utf-8").read()
        rec["v"] = [norm(d) for d in load_all(s)]; rec["ok"] = True
    except RecursionError as e: rec["ok"] = False; rec["e"] = "RecursionError"; rec["crash"] = True
    except Exception as e:
        rec["ok"] = False; rec["e"] = type(e).__name__ + ": " + str(e).split("\n")[0][:100]
        if type(e).__name__ not in ("ScannerError", "ParserError", "ComposerError", "ConstructorError", "ReaderError", "DuplicateKeyError", "YAMLError", "MarkedYAMLError", "UnicodeDecodeError"): rec["crash"] = True
    print(json.dumps(rec))
