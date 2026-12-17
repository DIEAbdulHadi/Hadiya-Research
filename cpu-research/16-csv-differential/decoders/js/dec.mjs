// Parse each CSV file (path per line on stdin) with one JS library; print one JSON line per file:
// {"f": path, "ok": true, "v": [[field, ...], ...]} or {"f": path, "ok": false, "e": message}.
// Usage: node dec.mjs papaparse|csv-parse|d3-dsv|csv-parser < list
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { Readable } from "node:stream";
const require = createRequire(import.meta.url);
const which = process.argv[2];
let parse;
if (which === "papaparse") {
  const Papa = require(process.env.PAPA_SRC || "papaparse");
  parse = async (t) => { const r = Papa.parse(t, { delimiter: ",", header: false, dynamicTyping: false, skipEmptyLines: false }); if (r.errors.length) throw new Error(r.errors.map((e) => e.code + ": " + e.message).join("; ")); return r.data; };
} else if (which === "csv-parse") {
  const { parse: p } = require(process.env.CSVPARSE_SRC || "csv-parse/sync");
  parse = async (t) => p(t, { relax_column_count: true, skip_empty_lines: false });
} else if (which === "d3-dsv") {
  const d3 = await import(process.env.D3DSV_SRC || "d3-dsv");
  parse = async (t) => d3.csvParseRows(t);
} else if (which === "csv-parser") {
  const csv = require(process.env.CSVPARSER_SRC || "csv-parser");
  parse = (t) => new Promise((res, rej) => {
    const rows = [];
    Readable.from([t]).pipe(csv({ headers: false, strict: false })).on("data", (o) => { const a = []; for (let i = 0; o[i] !== undefined; i++) a.push(o[i]); rows.push(a); }).on("end", () => res(rows)).on("error", rej);
  });
} else throw new Error("unknown library " + which);
const lines = readFileSync(0, "utf8").split("\n").filter(Boolean);
for (const f of lines) {
  let rec;
  try { const t = readFileSync(f, "utf8"); const v = await Promise.race([parse(t), new Promise((_, j) => setTimeout(() => j(new Error("TIMEOUT")), 5000))]); rec = { f, ok: true, v }; }
  catch (e) { rec = { f, ok: false, e: String(e && e.message || e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
}
