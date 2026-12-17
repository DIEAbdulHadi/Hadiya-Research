// Parse each media type (cases.jl on stdin, {"s"}) with one JavaScript library.
// content-type-3: content-type 3.1.1 parse (Express 5, body-parser 2; lenient by design).
// content-type-1: content-type 1.0.5 parse (Express 4, body-parser 1; throws on invalid input).
// media-typer-0.3: media-typer 0.3.0 parse (type-is 1.x in Express 4).
// Prints {"i", "ok": true, "t", "st", "p": [[name, value], ...]} or {"i", "ok": false, "e"}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const which = process.argv[2]; let f;
const split = (type) => { const i = type.indexOf("/"); return i < 0 ? [type, null] : [type.slice(0, i), type.slice(i + 1)]; };
if (which === "content-type-3") { const ct = await import("content-type");
  f = (s) => { const r = ct.parse(s); const [t, st] = split(r.type); return { t, st, p: Object.entries(r.parameters) }; }; }
else if (which === "content-type-1") { const ct = require("ct1");
  f = (s) => { const r = ct.parse(s); const [t, st] = split(r.type); return { t, st, p: Object.entries(r.parameters) }; }; }
else if (which === "media-typer-0.3") { const mt = require("mt03");
  f = (s) => { const r = mt.parse(s); return { t: r.type, st: r.subtype + (r.suffix ? "+" + r.suffix : ""), p: Object.entries(r.parameters || {}) }; }; }
else throw new Error("unknown " + which);
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const s = JSON.parse(l).s;
  try { out.push(JSON.stringify({ i, ok: true, ...f(s) })); } catch (e) { out.push(JSON.stringify({ i, ok: false, e: String(e && e.message || e).slice(0, 160) })); }
}
process.stdout.write(out.join("\n") + "\n");
