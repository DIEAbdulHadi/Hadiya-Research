# Generate (doc, ptr) pairs that stress RFC 6901 corners:
# escape order (~01, ~10, ~00, ~11), leading-zero / signed / dash array indices,
# invalid escapes (~, ~2, trailing ~), empty tokens (empty-string keys),
# missing-leading-slash, descent into scalars, unicode and odd keys, deep nesting.
import json, random, sys
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
random.seed(seed)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000

KEYS = ["foo","","a/b","c%d","e^f","g|h","i\\j","k\"l"," ","m~n","~","/","~0","~1",
        "0","01","-","a~b","x","αβ","🙂","nul\u0000","tab\tx","00","1","9"," a "]
def rand_doc(depth=0):
    r = random.random()
    if depth >= 3 or r < 0.25:
        return random.choice([0,1,-5,"s","",True,False,None,3.5,"🙂","~0","/"])
    if r < 0.62:
        n = random.randint(0,4)
        return {random.choice(KEYS): rand_doc(depth+1) for _ in range(n)}
    n = random.randint(0,4)
    return [rand_doc(depth+1) for _ in range(n)]

TOKENS = ["foo","","0","01","00","1","-","+1","1.0"," ","~0","~1","~01","~10","~00",
          "~11","~","~2","~x","a~1b","m~0n","a/b","c%d","αβ","🙂","9","2"," a ","-0","007"]
def rand_ptr(doc):
    r = random.random()
    if r < 0.05: return ""                       # whole doc
    if r < 0.10: return "foo"                     # no leading slash
    if r < 0.18:                                  # try to walk real keys of doc
        parts=[]; cur=doc
        for _ in range(random.randint(1,4)):
            if isinstance(cur,dict) and cur:
                k=random.choice(list(cur.keys())); parts.append(k.replace("~","~0").replace("/","~1")); cur=cur[k]
            elif isinstance(cur,list) and cur:
                i=random.randrange(len(cur)); parts.append(str(i)); cur=cur[i]
            else: break
        return "/"+"/".join(parts) if parts else ""
    n=random.randint(1,4)
    return "/"+"/".join(random.choice(TOKENS) for _ in range(n))

out = sys.argv[3] if len(sys.argv) > 3 else "cases"
import os; os.makedirs(out, exist_ok=True)
with open(f"{out}/cases.jl","w",encoding="utf-8") as fh:
    for i in range(N):
        d=rand_doc()
        p=rand_ptr(d)
        fh.write(json.dumps({"f":f"c{i:06d}","doc":d,"ptr":p},ensure_ascii=False)+"\n")
print("wrote", N, "to", f"{out}/cases.jl")
