# Decode each case (cases.jl on stdin) with cbor2.loads; print {"i", "ok", "v" | "e"}. CBOR2_PURE=1 forces the
# pure-Python decoder (cbor2 also ships a C extension, used by default when it is built).
import sys, json, os
if os.environ.get("CBOR2_SRC"): sys.path.insert(0, os.environ["CBOR2_SRC"])
if os.environ.get("CBOR2_PURE"): os.environ["CBOR2_BUILD_C_EXTENSION"] = "0"; sys.modules["_cbor2"] = None
import cbor2
for i, l in enumerate(sys.stdin):
    c = json.loads(l)
    try: rec = {"i": i, "ok": True, "v": repr(cbor2.loads(bytes.fromhex(c["hex"])))[:120]}
    except RecursionError as e: rec = {"i": i, "ok": False, "e": "CRASH RecursionError"}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(rec), flush=True)
