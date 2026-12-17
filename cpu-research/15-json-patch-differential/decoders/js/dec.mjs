// Apply each case file ({"doc": ..., "patch": [...]}) with one JSON Patch library; one JSON line per file.
// Usage: node dec.mjs fjp|rfc6902|jsonjoy|dharmafly|bruth|immutable < list-of-paths
import fs from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const which = process.argv[2];
const clone = (x) => JSON.parse(JSON.stringify(x));
let apply;
if (which === "fjp") { const f = require(process.env.FJP_SRC || "fast-json-patch"); apply = (d, p) => f.applyPatch(d, p, true, false).newDocument; }
else if (which === "rfc6902") { const r = process.env.RFC6902_SRC ? await import(process.env.RFC6902_SRC) : require("rfc6902"); apply = (d, p) => { const doc = clone(d); const box = { doc }; const ops = clone(p).map((o) => ({ ...o, path: "/doc" + (o.path ?? ""), ...(o.from !== undefined ? { from: "/doc" + o.from } : {}) })); for (const o of p) if (typeof o.path !== "string" || ("from" in o && typeof o.from !== "string")) throw new Error("bad op");
  // the document is boxed under "/doc" so that root operations work; a pointer that is not "" and does not start
  // with "/" would then become valid ("/doc" + "a"), so reject it here as rfc6902's Pointer.fromJSON does
  for (const o of p) for (const k of ["path", "from"]) if (typeof o[k] === "string" && o[k] !== "" && !o[k].startsWith("/")) throw new Error("Invalid JSON Pointer: " + o[k]); const res = r.applyPatch(box, ops); const err = res.find((e) => e); if (err) throw err; return box.doc; }; }
else if (which === "jsonjoy") { const { applyPatch, validateOperations } = require("json-joy/lib/json-patch"); apply = (d, p) => { if (process.env.JSONJOY_VALIDATE) validateOperations(clone(p)); return applyPatch(clone(d), clone(p), { mutate: true }).doc; }; }
else if (which === "dharmafly") { const j = require("jsonpatch"); apply = (d, p) => j.apply_patch(clone(d), clone(p)); }
else if (which === "bruth") { const j = require("json-patch"); apply = (d, p) => { const doc = clone(d); const box = { doc }; j.apply(box, clone(p).map((o) => ({ ...o, path: "/doc" + o.path, ...(o.from !== undefined ? { from: "/doc" + o.from } : {}) }))); return box.doc; }; }
else if (which === "immutable") { const { immutableJSONPatch } = require("immutable-json-patch"); apply = (d, p) => immutableJSONPatch(clone(d), clone(p)); }
const paths = fs.readFileSync(0, "utf8").split("\n").filter(Boolean);
for (const f of paths) {
  const rec = { f };
  try { const c = JSON.parse(fs.readFileSync(f, "utf8")); const v = apply(c.doc, c.patch); const out = v === undefined ? null : v; try { JSON.stringify(out); } catch (e) { rec.ok = false; rec.e = "CRASH result is a circular structure"; rec.panic = true; rec.circular = true; process.stdout.write(JSON.stringify(rec) + "\n"); continue; } rec.ok = true; rec.v = out; }
  catch (e) { rec.ok = false; rec.e = String(e && e.message || e).slice(0, 200); if (e instanceof RangeError) rec.panic = true; else if (e instanceof TypeError && /^Cannot read prop/.test(e.message)) rec.untyped = true; }
  process.stdout.write(JSON.stringify(rec) + "\n");
}
