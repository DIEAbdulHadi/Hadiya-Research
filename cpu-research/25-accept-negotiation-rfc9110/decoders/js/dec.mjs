// For each {h, offers} (cases.jl on stdin), report which offers a JS negotiation library accepts and in what order.
//   negotiator: new Negotiator({headers:{accept:h}}).mediaTypes(offers) -> acceptable offers, best first.
//   accepts: the accepts package (wraps negotiator) .types(offers).
// Prints {"i","ok":true,"order":[...]} (acceptable offers, best first) or {"i","ok":false,"e":...}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const which = process.argv[2]; let f;
if (which === "negotiator") { const Negotiator = require("negotiator");
  f = (h, offers) => new Negotiator({ headers: { accept: h } }).mediaTypes(offers); }
else if (which === "accepts") { const accepts = require("accepts");
  f = (h, offers) => accepts({ headers: { accept: h } }).types(offers); }
else throw new Error("unknown " + which);
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const { h, offers } = JSON.parse(l);
  try { out.push(JSON.stringify({ i, ok: true, order: f(h, offers) })); } catch (e) { out.push(JSON.stringify({ i, ok: false, e: String(e && e.message || e).slice(0, 120) })); }
}
process.stdout.write(out.join("\n") + "\n");
