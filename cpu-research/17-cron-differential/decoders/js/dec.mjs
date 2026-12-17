// Next 3 run times for each case (cases.jl on stdin). Usage: node dec.mjs cron-parser|croner|cron
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2]; let next3;
if (which === "cron-parser") { const { CronExpressionParser } = require(process.env.CRONPARSER_SRC || "cron-parser"); next3 = (e, s) => { const it = CronExpressionParser.parse(e, { currentDate: s, tz: "UTC", strict: false }); return [0, 1, 2].map(() => it.next().toDate()); }; }
else if (which === "croner") { const { Cron } = require(process.env.CRONER_SRC || "croner"); next3 = (e, s) => { const r = new Cron(e, { timezone: "UTC" }).nextRuns(3, s); if (r.length < 3) throw new Error("fewer than 3 runs: " + r.length); return r; }; }
else if (which === "cron") { const { CronTime } = require(process.env.CRON_SRC || "cron"); const { DateTime } = require("luxon"); next3 = (e, s) => { const ct = new CronTime(e, "Etc/UTC"); let d = DateTime.fromJSDate(s, { zone: "Etc/UTC" }); const out = []; for (let k = 0; k < 3; k++) { d = ct.getNextDateFrom(d); out.push(d.toJSDate()); } return out; }; }
else throw new Error("unknown " + which);
const iso = (d) => new Date(d).toISOString().replace(".000Z", "Z");
const lines = readFileSync(0, "utf8").split("\n").filter(Boolean);
lines.forEach((l, i) => {
  const c = JSON.parse(l); let rec;
  try { rec = { i, ok: true, v: next3(c.e, new Date(c.start)).map(iso) }; } catch (e) { rec = { i, ok: false, e: String(e && e.message || e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
});
