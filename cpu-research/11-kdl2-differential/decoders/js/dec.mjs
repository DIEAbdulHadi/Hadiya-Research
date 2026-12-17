// Batch KDL 2.0 decoder for differential testing.
// Usage: node dec.mjs kdljs|bgotink < list-of-paths  ->  one JSON line per file.
import fs from "node:fs";
const which = process.argv[2];
const num = (x) => typeof x === "bigint" ? x.toString()
  : Number.isNaN(x) ? "nan" : x === Infinity ? "inf" : x === -Infinity ? "-inf"
  : Object.is(x, -0) ? "-0.0" : String(x);
function val(x, tag) {
  tag = tag ?? null;
  if (typeof x === "string") return {t: tag, k: "s", v: x};
  if (typeof x === "boolean") return {t: tag, k: "b", v: x};
  if (x === null) return {t: tag, k: "z", v: null};
  if (typeof x === "number" || typeof x === "bigint") return {t: tag, k: "n", v: num(x)};
  return {t: tag, k: "?", v: String(x)};
}
let parse, isErr;
if (which === "kdljs") {
  const k = await import(process.env.KDLJS_SRC ? process.env.KDLJS_SRC + "/src/index.js" : "kdljs");
  const node = (n) => ({
    t: n.tags.name ?? null, n: n.name,
    a: n.values.map((v, i) => val(v, n.tags.values[i])),
    p: Object.entries(n.properties).map(([k, v]) => [k, val(v, n.tags.properties[k])]),
    c: n.children.map(node)});
  parse = (text) => {
    const r = k.parse(text);
    if (r.errors && r.errors.length) { const e = new Error(String(r.errors[0].message ?? r.errors[0])); e.kdl = true; throw e; }
    return r.output.map(node);
  };
} else {
  const b = await import("@bgotink/kdl");
  const node = (n) => {
    const a = [], p = [];
    for (const e of n.entries) {
      const v = val(e.getValue(), e.getTag());
      if (e.getName() === null) a.push(v); else p.push([e.getName(), v]);
    }
    return {t: n.getTag(), n: n.getName(), a, p, c: n.children ? n.children.nodes.map(node) : []};
  };
  parse = (text) => b.parse(text).nodes.map(node);
}
const dec = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
const paths = fs.readFileSync(0, "utf8").split("\n").filter(Boolean);
const out = [];
for (const f of paths) {
  const rec = {f};
  let text;
  const raw = fs.readFileSync(f);
  try { text = dec.decode(raw); } catch { rec.ok = false; rec.e = "not UTF-8"; out.push(JSON.stringify(rec)); continue; }
  try { rec.v = parse(text); rec.ok = true; }
  catch (e) {
    rec.ok = false; rec.e = String(e && e.message || e).slice(0, 300);
    const known = e && (e.kdl || e.name === "InvalidKdlError" || /InvalidKdl/.test(e.constructor?.name ?? ""));
    if (!known) { rec.panic = true; rec.e = "CRASH " + (e?.constructor?.name ?? "") + ": " + rec.e; }
  }
  out.push(JSON.stringify(rec));
}
fs.writeSync(1, out.join("\n") + "\n");
