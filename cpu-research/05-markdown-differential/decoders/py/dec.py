# Usage: python3 -I dec.py cmark|markdown-it-py < in.jsonl > out.jsonl
import ctypes, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
which = sys.argv[1]
if which == "cmark":
    lib = ctypes.CDLL(os.environ.get("CMARK_LIB", os.path.join(here, "..", "src", "cmark", "build", "src", "libcmark.so")))
    lib.cmark_markdown_to_html.restype = ctypes.c_void_p
    lib.cmark_markdown_to_html.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_int]
    libc = ctypes.CDLL(None)
    libc.free.argtypes = [ctypes.c_void_p]
    CMARK_OPT_UNSAFE = 1 << 17
    def render(s):
        b = s.encode("utf-8")
        p = lib.cmark_markdown_to_html(b, len(b), CMARK_OPT_UNSAFE)
        out = ctypes.string_at(p).decode("utf-8", "replace")
        libc.free(p)
        return out
elif which == "markdown-it-py":
    sys.path.insert(0, os.path.join(here, "lib"))
    from markdown_it import MarkdownIt
    md = MarkdownIt("commonmark")
    render = md.render
else:
    raise SystemExit("unknown renderer")
for line in sys.stdin:
    if not line.strip():
        continue
    o = json.loads(line)
    try:
        r = {"id": o["id"], "html": render(o["md"])}
    except Exception as e:
        r = {"id": o["id"], "err": repr(e)[:200]}
    sys.stdout.write(json.dumps(r) + "\n"); sys.stdout.flush()
