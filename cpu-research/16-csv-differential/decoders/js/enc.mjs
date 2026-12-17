// Write each table (path of a JSON file per stdin line) with one JS library; print {"f", "ok", "t": text}.
// Usage: node enc.mjs papaparse|csv-stringify|d3-dsv
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2]; let w;
if (which === "papaparse") { const Papa = require(process.env.PAPA_SRC || "papaparse"); w = (rows) => Papa.unparse(rows, { delimiter: ",", newline: "\r\n" }); }
else if (which === "csv-stringify") { const { stringify } = require(process.env.CSVSTRINGIFY_SRC || "csv-stringify/sync"); w = (rows) => stringify(rows); }
else if (which === "d3-dsv") { const d3 = await import(process.env.D3DSV_SRC || "d3-dsv"); w = (rows) => d3.csvFormatRows(rows); }
else throw new Error("unknown " + which);
for (const f of readFileSync(0, "utf8").split("\n").filter(Boolean)) {
  let rec; try { rec = { f, ok: true, t: w(JSON.parse(readFileSync(f, "utf8"))) }; } catch (e) { rec = { f, ok: false, e: String(e.message).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
}
