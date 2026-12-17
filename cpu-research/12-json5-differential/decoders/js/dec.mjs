// Batch JSON5 decoder for differential testing.
// Usage: node dec.mjs json5|eval < list-of-paths. "eval" is the suite's own reference: the text evaluated as an
// ECMAScript expression in an empty context (only meaningful for documents that are valid JSON5).
import fs from "node:fs";
import vm from "node:vm";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const which = process.argv[2];
const num = (x) => Number.isNaN(x) ? "nan" : x === Infinity ? "inf" : x === -Infinity ? "-inf" : Object.is(x, -0) ? "-0.0" : String(x);
function conv(v) {
  if (Array.isArray(v)) return {a: v.map(conv)};
  if (v === null) return {z: null};
  if (typeof v === "object") return {o: Object.keys(v).map(k => [k, conv(v[k])])};
  if (typeof v === "string") return {s: v};
  if (typeof v === "number") return {n: num(v)};
  if (typeof v === "boolean") return {b: v};
  return {"?": String(v)};
}
let parse;
if (which === "json5") {
  const J = process.env.JSON5_SRC ? require(process.env.JSON5_SRC) : require("json5");
  parse = (t) => J.parse(t);
} else {
  parse = (t) => vm.runInNewContext("(" + t + "\n)", Object.create(null), {timeout: 1000});
}
const dec = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
const out = [];
for (const f of fs.readFileSync(0, "utf8").split("\n").filter(Boolean)) {
  const rec = {f};
  const raw = fs.readFileSync(f);
  let text;
  try { text = dec.decode(raw); } catch { rec.ok = false; rec.e = "not UTF-8"; out.push(JSON.stringify(rec)); continue; }
  try { rec.v = conv(parse(text)); rec.ok = true; }
  catch (e) {
    rec.ok = false; rec.e = String(e && e.message || e).slice(0, 300);
    if (which === "json5" && !(e instanceof SyntaxError)) { rec.panic = true; rec.e = "CRASH " + (e?.constructor?.name ?? "") + ": " + rec.e; }
  }
  out.push(JSON.stringify(rec));
}
fs.writeSync(1, out.join("\n") + "\n");
