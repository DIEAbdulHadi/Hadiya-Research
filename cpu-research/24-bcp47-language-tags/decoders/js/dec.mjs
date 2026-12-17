// Parse each tag (cases.jl on stdin, {"s"}) with one JS library and report whether it accepts the tag as well-formed.
//   bcp-47          : parse with a warning callback; well-formed iff no warning was raised.
//   bcp47           : parse returns an object for a well-formed tag, null/undefined otherwise.
//   language-tags-<v>: a copy of mattcg/language-tags 2.1.0 in ltfix/lib-<v>; accepted iff .valid() has no
//                      structural error (ERR_UNKNOWN on an empty subtag or a malformed subtag). .valid() is the
//                      library's validity check; here we read "accepted" as "no structural/empty-subtag error".
// Prints {"i","accept":bool} or {"i","accept":false,"e":...}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module"; import { fileURLToPath } from "node:url"; import { dirname, join } from "node:path";
const HERE = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const which = process.argv[2]; let f;
if (which === "bcp-47") { const { parse } = await import("bcp-47");
  f = (s) => { let w = 0; parse(s, { warning: () => { w++; } }); return w === 0; }; }
else if (which === "bcp47") { const bcp47 = require("bcp47");
  f = (s) => { const r = bcp47.parse(s); return !!r; }; }
else if (which.startsWith("language-tags-")) { const { default: Tag } = await import(join(HERE, `language-tags-${which.slice("language-tags-".length)}`, "Tag.js"));
  f = (s) => new Tag(s).valid(); }
else throw new Error("unknown " + which);
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const s = JSON.parse(l).s;
  try { out.push(JSON.stringify({ i, accept: f(s) })); } catch (e) { out.push(JSON.stringify({ i, accept: false, e: String(e && e.message || e).slice(0, 120) })); }
}
process.stdout.write(out.join("\n") + "\n");
