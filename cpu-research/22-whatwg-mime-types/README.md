# 22. WHATWG MIME type parsing in Node and its fetch

**Question:** Every `Content-Type` header a browser or a server-side `fetch` reads goes through the WHATWG "parse a
MIME type" steps. Node has two copies of them: `util.MIMEType`, and the parser inside undici, the library behind
Node's `fetch`, `Request`, `Response` and `.blob()`. The npm package `whatwg-mimetype` (used by jsdom) is a third. Do
they follow the standard on Node 22, 24 and 26?

**Answer:** `whatwg-mimetype` and `util.MIMEType` on Node 24 and 26 are exact on all 958 WPT cases and 30,000
generated strings. **Node 22's `util.MIMEType` has one new bug, which I fixed with a test**: a quoted value left open
at the end of the input keeps the trailing whitespace that the standard removes first, or is dropped because of it.
Node 24 and 26 do not have it, because the parser was rewritten in October 2026; Node 22 is still a maintained LTS
line. The fetch side (undici) on Node 22 and 24 has three parsing bugs that undici already fixed on main in September
2026 but never put in its 6.x and 7.x releases, which are the ones Node 22 and 24 ship. I backported that fix to 7.x
and tested it.

## What I ran

| Parser | Where it is used | Versions |
|---|---|---|
| whatwg-mimetype | jsdom | 5.0.0 |
| Node `util.MIMEType` | Node core, `data:` URLs in Node | Node 22.23.5, 24.24.0, 26.15.0 |
| undici (`Response.blob().type`) | Node's `fetch` | 6.29.1 in Node 22, 7.30.4 in Node 24, 8.14.1 in Node 26; also the packages 6.29.2 and 7.30.5 |

**Reference** (`tools/ref.py`): "parse a MIME type" and "serialize a MIME type" from the MIME Sniffing Standard
(sections 4.4 and 4.5), "collect an HTTP quoted string" from the Fetch Standard, and Fetch's "extract a MIME type"
for header values (with "get, decode, and split"). It matches all 958 WPT cases.

**Inputs:** the WPT MIME type cases (`mimesniff/mime-types/resources`, 958 cases) and the WPT
`fetch/content-type` cases (20 header lists, run through both `Request` and `Response`), at WPT 56b507d; and 30,000
generated strings (`tools/gen.py`, seed 1): quoted values with escapes, open quotes at the end, whitespace of every
kind in every place, empty and repeated parameters, mixed case, `` ` ``, bytes 0x80-0xFF, characters above 0xFF and
control characters.

For undici I compare the type of the `Blob` from `new Response("x", {headers}).blob()` with "extract a MIME type".
Two differences come from the `Blob` constructor and not from the parser: it lowercases the whole type, and it
empties a type that has any character outside U+0020-U+007E. `tools/classify_undici.py` counts those apart. Both are
already listed as expected failures in undici's own WPT expectations.

## Results

`results/run-N30000-FIXED.txt` (the whole output of `N=30000 FIXED=1 ./run.sh`).

| Parser | WPT (958) | Generated (30,000) |
|---|---|---|
| whatwg-mimetype 5.0.0 | **958** | **30,000** |
| `util.MIMEType`, Node 26 and 24 | **958** | **30,000** |
| `util.MIMEType`, Node 22 / with my patch | 958 / 958 | 29,984 / **30,000** |

| fetch Blob type | WPT: match / listed Blob differences / other | Generated: other |
|---|---|---|
| undici 8.14.1 (Node 26) | 695 / 263 / **0** | **0** |
| undici 7.30.4 (Node 24), 7.30.5, 6.29.1 (Node 22), 6.29.2 | 693 / 262 / 3 | 131 |
| undici 7.30.5 with my backport | 695 / 263 / **0** | **0** |

WPT `fetch/content-type` through `Request` and `Response`: 38 of 40 on Node 22, 24 and 26. The two failures are the
`Blob` lowercasing `charset=GBK` (listed, below).

## Every finding

**New bug, fixed and tested (1):**

- **Node 22 `util.MIMEType`: a quoted value that is still open at the end of the input keeps the input's trailing
  whitespace.** The standard removes leading and trailing HTTP whitespace from the input before anything else.
  Node 22 does that for the end of the parameter list, but the quoted-string branch reads to the end of the
  untrimmed string. So `a/b;x="y  ` gives `a/b;x="y  "` (should be `a/b;x=y`), and `a/b;x="y\n` drops the parameter
  (`a/b`), because the newline is not allowed in a value. 16 of 30,000 generated strings; WPT has no such case. Node
  also uses this parser for `data:` URLs. I found no report of it in Node's tracker. Node 24 and 26 are right,
  because pull request #66369 ("util: make mime parsing faster", merged October 2026) rewrote the parser; that
  rewrite is not in v22.x.
  Patch `fixes/node-v22-mime-unclosed-quote-trailing-whitespace.patch` (against v22.23.5): the quoted-string match
  stops at the end of the trimmed input. It adds `test/parallel/test-mime-trailing-whitespace.js` (8 cases). Node's
  own `test-mime-api.js` and `test-mime-whatwg.js` pass before and after; the new test fails before and passes after.
  I ran them by loading Node's `lib/internal/mime.js` outside Node with stand-ins for its primordials
  (`decoders/node22/`), not by building Node.

**Known bugs found again (4):**

- **undici 6.x and 7.x (the `fetch` in Node 22 and 24):** three parser bugs that undici fixed on main in pull
  request #5812 (September 2026, released in 8.x) and did not backport: `` ` `` is not taken as a token character, so
  `` x/a`b `` or a parameter named `` ` `` fails; a parameter value of only whitespace is kept as `" "` when another
  parameter follows (the trailing trim never looks at the first character); and type and parameter names
  are lowercased with JavaScript's `toLowerCase`, so U+212A KELVIN SIGN becomes `k` and an invalid name becomes valid.
  131 of 30,000 generated strings and 3 WPT cases.
  I backported the fix to v7.x: `fixes/undici-v7-backport-of-5812-mime-parsing.patch` (against v7.30.5; 7.x already
  has the `asciiLowercase` helper, so only the parser changes and the trim fix are needed). It adds
  `test/fetch/mime-backport-5812.js` (6 cases). undici's own `test/fetch/data-uri.js` and
  `test/infra/collect-a-sequence-of-code-points.js` pass before and after (20 of 20); my test fails before and passes
  after. After it, 7.30.5 has no difference left except the two listed `Blob` ones. v6.x has the same three bugs; I did
  not make a 6.x patch.
- **undici, every version: the `Blob` type is lowercased whole** (`text/html;charset=GBK` becomes
  `text/html;charset=gbk`), because `.blob()` passes the serialized type to `new Blob()`, whose constructor
  lowercases it. Fetch says the Blob's type is the MIME type as serialized. Listed in undici's WPT expectations.
- **undici, every version: a type with a character outside U+0020-U+007E becomes `""`**, also from the `Blob`
  constructor. Listed in undici's WPT expectations.
- **Node 22 `util.MIMEType` is quadratic on long runs of whitespace:** a parameter value with 80,000 spaces in it
  takes 5.1 seconds on Node 22 and under 10 milliseconds on Node 24 and 26. Pull request #63916 (open) fixes this for the old
  parser; the October rewrite removed it from 24 and 26.

**Recorded, not counted:**

- WPT's MIME type file also tests `new Blob([], {type})` and `new File()` (the "Blob/File" half of its cases). That is
  Node's own `Blob`, not a MIME parser, and I did not score it.
- I checked the five undici packages and the three bundled copies separately; the bundled ones behave exactly like
  the matching packages.

## Limits

- One machine, Linux x64. Node 22 is the system Node; 24 and 26 come from the `node` npm package.
- Node was not rebuilt with my patch. Its MIME tests ran against the patched `lib/internal/mime.js` loaded on its
  own, which is the only file the patch changes.
- I did not test RFC 9110 media type parsers (`content-type`, `media-typer`, Go's `mime.ParseMediaType`), which follow
  a different grammar. They are the next study.

## Run it

```sh
./run.sh                  # all parsers on WPT and 30,000 generated strings (about 20 seconds after npm install)
FIXED=1 ./run.sh          # also Node 22's and undici 7's own tests before and after my patches, and new scores
N=3000 SEED=2 ./run.sh    # another sample
```

Needs Node 22+ with npm, Python 3.10+ and git. npm downloads Node 22.23.5, 24.24.0 and 26.15.0.

## Upstream status

Not sent yet: the Node v22.x patch (it would go to the v22.x-staging branch, since main no longer has this code) and
the undici v7.x backport.
