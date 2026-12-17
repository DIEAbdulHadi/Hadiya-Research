// Self round trip: write each table with the library's writer and read it back with the same library's reader.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2];
let w, r;
if (which === "papaparse") { const P = require(process.env.PAPA_SRC || "papaparse"); w = (x) => P.unparse(x, { delimiter: ",", newline: "\r\n" }); r = (t) => P.parse(t, { delimiter: ",", skipEmptyLines: false }).data; }
if (which === "d3-dsv") { const d3 = await import(process.env.D3DSV_SRC || "d3-dsv"); w = (x) => d3.csvFormatRows(x); r = (t) => d3.csvParseRows(t); }
if (which === "csv") { const { stringify } = require("csv-stringify/sync"); const { parse } = require("csv-parse/sync"); w = (x) => stringify(x); r = (t) => parse(t, { relax_column_count: true }); }
let ok = 0, bad = 0; const ex = [];
for (const f of readFileSync(0, "utf8").split("\n").filter(Boolean)) {
  const rows = JSON.parse(readFileSync(f, "utf8")); let back; try { back = r(w(rows)); } catch (e) { back = "ERR " + e.message; }
  if (JSON.stringify(back) === JSON.stringify(rows)) ok++; else { bad++; if (ex.length < 3) ex.push([rows, w(rows), back]); }
}
console.log(which, "self round trip ok", ok, "lost or changed", bad); for (const e of ex) console.log("  ", JSON.stringify(e).slice(0, 160));
