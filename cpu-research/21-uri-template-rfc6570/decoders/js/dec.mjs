// Expand each case (cases.jl on stdin: {"t", "v"}) with one JS library. Prints {"i", "ok", "s"} or {"i", "ok": false, "e"}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2]; let f;
if (which === "url-template") { const { parseTemplate } = await import(process.env.URLTEMPLATE_SRC || "url-template"); f = (t, v) => parseTemplate(t).expand(v); }
else if (which === "uri-templates") { const UriTemplate = require(process.env.URITEMPLATES_SRC || "uri-templates"); f = (t, v) => new UriTemplate(t).fill(v); }
else if (which === "uritemplate") { const UriTemplate = require(process.env.URITEMPLATE_SRC || "uritemplate"); f = (t, v) => UriTemplate.parse(t).expand(v); }
else throw new Error("unknown " + which);
readFileSync(0, "utf8").split("\n").filter(Boolean).forEach((l, i) => {
  const c = JSON.parse(l); let rec;
  try { rec = { i, ok: true, s: String(f(c.t, c.v)) }; } catch (e) { rec = { i, ok: false, e: String(e && e.message || e).slice(0, 160) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
});
