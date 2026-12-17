# HTML normalizer for comparing Markdown renderers. It removes differences
# that do not change meaning: attribute order, entity spelling, whitespace
# between block tags, and runs of whitespace outside <pre>.
from html.parser import HTMLParser
import re

BLOCK = set("""article header aside hgroup blockquote hr iframe body li map button
object canvas ol caption output col p colgroup pre dd progress div section dl table
td dt tbody embed textarea fieldset tfoot figcaption th figure thead footer tr form
ul h1 h2 h3 h4 h5 h6 video script style""".split())
WS = re.compile(r"\s+")

def esc(s, quote=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if quote:
        s = s.replace('"', "&quot;")
    return s

class N(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        # Parse <script> and <style> content like any other text, so that
        # equivalent escaping (&quot; or ") inside them compares equal.
        self.CDATA_CONTENT_ELEMENTS = ()
        self.out = []
        self.pre = 0
        self.last = "start"
    def _strip_tail(self):
        if self.out and self.last == "data":
            self.out[-1] = self.out[-1].rstrip()
    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.pre += 1
        if tag in BLOCK:
            self._strip_tail()
        a = "".join(" %s" % k if v is None else ' %s="%s"' % (k, esc(v, True)) for k, v in sorted(attrs))
        self.out.append("<%s%s>" % (tag, a))
        self.last = "starttag" if tag not in BLOCK else "blockstart"
    def handle_startendtag(self, tag, attrs):
        if tag in BLOCK:
            self._strip_tail()
        a = "".join(" %s" % k if v is None else ' %s="%s"' % (k, esc(v, True)) for k, v in sorted(attrs))
        self.out.append("<%s%s>" % (tag, a))
        self.last = "blockend" if tag in BLOCK else "starttag"
    def handle_endtag(self, tag):
        if tag == "pre":
            self.pre = max(0, self.pre - 1)
        if tag in BLOCK:
            self._strip_tail()
        self.out.append("</%s>" % tag)
        self.last = "blockend" if tag in BLOCK else "endtag"
    def handle_data(self, data):
        if not self.pre:
            data = WS.sub(" ", data)
            if self.last in ("blockstart", "blockend", "start"):
                data = data.lstrip()
        if data:
            self.out.append(esc(data))
            self.last = "data"
    def handle_comment(self, data):
        self.out.append("<!--%s-->" % data); self.last = "other"
    def handle_decl(self, decl):
        self.out.append("<!%s>" % decl); self.last = "other"
    def handle_pi(self, data):
        self.out.append("<?%s>" % data); self.last = "other"
    def unknown_decl(self, data):
        self.out.append("<![%s]>" % data); self.last = "other"

def normalize(html):
    p = N()
    try:
        p.feed(html)
        p.close()
    except Exception:
        return "PARSE-FAIL:" + html
    s = "".join(p.out).strip()
    return s
