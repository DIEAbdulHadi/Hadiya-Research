// How popular JavaScript libraries read ISO 8601 / RFC 3339 timestamps whose fraction has 1 to 15 digits.
// Each library gets the same COUNT timestamps (seeded); a result is right when it is the exact instant with the
// fraction cut to milliseconds (what Date can hold, and the truncation TOML and RFC 3339 users expect).
// Local times (no offset) are read in UTC: run with TZ=UTC.
// Usage: TZ=UTC node survey.mjs COUNT SEED   (patched copies: DAYJS_SRC, JOI_SRC, TOMLNODE_SRC)
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const [count, seed] = [Number(process.argv[2] || 3000), Number(process.argv[3] || 1)];
let x = seed >>> 0; const rnd = () => ((x = (x * 1664525 + 1013904223) >>> 0) / 2 ** 32);
const pick = (a) => a[Math.floor(rnd() * a.length)];
const cases = [];
for (let i = 0; i < count; i++) {
  const n = 1 + Math.floor(rnd() * 15), zeros = rnd() < 0.34 ? 1 + Math.floor(rnd() * 3) : 0;
  let frac = "0".repeat(zeros); for (let j = 0; j < n; j++) frac += String(Math.floor(rnd() * 10)); frac = frac.slice(0, 15);
  const off = pick(["Z", "+05:30", "-08:00", ""]);
  const y = pick(["1979", "2000", "2024", "2099"]), s = `${y}-05-27T00:59:59.${frac}${off}`;
  const ms = Number(frac.padEnd(3, "0").slice(0, 3));
  let t = Date.UTC(Number(y), 4, 27, 0, 59, 59, ms);
  if (off === "+05:30") t -= 330 * 60000; if (off === "-08:00") t += 480 * 60000;
  cases.push({ s, t, off });
}
const dayjs = (await import(process.env.DAYJS_SRC || "dayjs")).default;
const moment = require("moment"); const { DateTime } = require("luxon"); const { parseISO } = require("date-fns");
const Joi = require(process.env.JOI_SRC || "joi"); const yup = require("yup"); const { z } = require("zod");
const YAML = require("yaml"); const tomlNode = require(process.env.TOMLNODE_SRC || "toml"); const iarna = require("@iarna/toml");
const smol = await import("smol-toml"); const { load: jstoml } = await import("js-toml");
const { parseTOML, getStaticTOMLValue } = await import("toml-eslint-parser");
const libs = {
  "new Date() (V8 itself)": (s) => new Date(s),
  "dayjs": (s) => dayjs(s).toDate(),
  "moment": (s) => moment.utc(s, moment.ISO_8601).toDate(),
  "luxon": (s) => DateTime.fromISO(s, { zone: "utc" }).toJSDate(),
  "date-fns parseISO": (s) => parseISO(s),
  "joi date()": (s) => Joi.date().validate(s).value,
  "yup date()": (s) => yup.date().cast(s),
  "zod coerce.date()": (s) => z.coerce.date().parse(s),
  "yaml (timestamp, YAML 1.1)": (s) => YAML.parse("a: " + s, { version: "1.1" }).a,
  "toml (toml-node)": (s, off) => off ? tomlNode.parse("a = " + s).a : null,
  "@iarna/toml": (s, off) => off ? iarna.parse("a = " + s).a : null,
  "smol-toml": (s) => smol.parse("a = " + s).a,
  "js-toml": (s) => jstoml("a = " + s).a,
  "toml-eslint-parser": (s) => getStaticTOMLValue(parseTOML("a = " + s)).a,
};
console.log(`${count} timestamps (seed ${seed}); wrong = a valid Date with another instant`);
for (const [name, f] of Object.entries(libs)) {
  let right = 0, wrong = 0, other = 0, na = 0; let ex = null;
  for (const c of cases) {
    let d; try { d = f(c.s, c.off); } catch { other++; continue; }
    if (d === null) { na++; continue; }
    if (!(d instanceof Date) || isNaN(d)) { other++; continue; }
    if (d.getTime() === c.t) right++; else { wrong++; ex = ex || `${c.s} -> ${d.toISOString()}`; }
  }
  console.log(`${name.padEnd(28)} right ${String(right).padStart(5)}  wrong ${String(wrong).padStart(5)}  no Date ${String(other).padStart(4)}${na ? `  not applicable ${na}` : ""}${ex ? "  e.g. " + ex : ""}`);
}
