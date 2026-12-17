// Batch TOML decoder: one JSON line per input path, values in toml-test's tagged form.
// Usage: node dec.mjs jstoml|eslint|smol < list-of-paths
// js-toml returns plain JS numbers for both integers and floats (bigint only past 2^53), so its numbers are
// tagged "number" and compared by value only.
import fs from "node:fs";
// JSTOML_SRC / ESLINT_SRC / SMOL_SRC = path to a patched source entry point (see tsrun/ for the flags)
const { load } = await import(process.env.JSTOML_SRC || "js-toml");
const { parseTOML, getStaticTOMLValue, traverseNodes } = await import(process.env.ESLINT_SRC || "toml-eslint-parser");
const smol = await import(process.env.SMOL_SRC || "smol-toml");
const which = process.argv[2];
const t = (type, value) => ({ type, value });
const fnum = (x) => Number.isNaN(x) ? "nan" : x === Infinity ? "inf" : x === -Infinity ? "-inf" : (Object.is(x, -0) ? "-0.0" : String(x));
const TAG = Symbol("tag");
function tag(v) {
  if (v && typeof v === "object" && v[TAG]) return v[TAG];
  if (typeof v === "bigint") return t("integer", v.toString());
  if (typeof v === "boolean") return t("bool", String(v));
  if (typeof v === "string") return t("string", v);
  if (typeof v === "number") return t(which === "smol" ? "float" : "number", fnum(v));
  if (v instanceof Date) {
    if (which === "jstoml") {
      const k = v.kind; const iso = v.toISOString();
      if (k === "offset-date-time") return t("datetime", iso);
      if (k === "local-date-time") return t("datetime-local", iso);
      if (k === "local-date") return t("date-local", iso);
      return t("time-local", iso);
    }
    if (which === "smol") {
      const k = v.isDate?.() ? "date-local" : v.isTime?.() ? "time-local" : v.isLocal?.() ? "datetime-local" : "datetime";
      return t(k, v.toISOString());
    }
  }
  if (Array.isArray(v)) return v.map(tag);
  if (v && typeof v === "object") { const o = {}; for (const [k, x] of Object.entries(v)) o[k] = tag(x); return o; }
  return t("UNKNOWN", String(v));
}
function eslintParse(src) {
  const ast = parseTOML(src, { tomlVersion: "1.1.0" });
  traverseNodes(ast, { enterNode(n) {
    if (n.type !== "TOMLValue") return;
    let tg;
    if (n.kind === "integer") tg = t("integer", n.bigint.toString());
    else if (n.kind === "float") tg = t("float", fnum(n.value));
    else if (n.kind === "boolean") tg = t("bool", String(n.value));
    else if (n.kind === "string") tg = t("string", n.value);
    else {
      // the Date the parser gives users (node.value), not the source text (node.datetime)
      const iso = n.value.toISOString();
      const kind = { "offset-date-time": "datetime", "local-date-time": "datetime-local", "local-date": "date-local", "local-time": "time-local" }[n.kind];
      tg = t(kind, kind === "datetime" ? iso : kind === "datetime-local" ? iso.slice(0, -1) : kind === "date-local" ? iso.slice(0, iso.indexOf("T")) : iso.slice(iso.indexOf("T") + 1, -1));
    }
    n.value = { [TAG]: tg };
  }, leaveNode() {} });
  return getStaticTOMLValue(ast);
}
const parse = which === "jstoml" ? (s) => load(s) : which === "eslint" ? eslintParse : (s) => smol.parse(s, { integersAsBigInt: true });
const paths = fs.readFileSync(0, "utf8").split("\n").filter(Boolean);
const dec = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });  // keep a BOM: the parser decides
for (const f of paths) {
  const rec = { f };
  try {
    let src;
    try { src = dec.decode(fs.readFileSync(f)); } catch { throw new SyntaxError("invalid UTF-8"); }
    rec.v = tag(parse(src)); rec.ok = true;
  } catch (e) {
    rec.ok = false; rec.e = String(e && e.message || e).slice(0, 300);
    if (e instanceof RangeError || e instanceof TypeError || e instanceof ReferenceError) rec.panic = true;
  }
  process.stdout.write(JSON.stringify(rec) + "\n");
}
