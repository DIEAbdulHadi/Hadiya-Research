// Parse each {"s"} (cases.jl on stdin) with tough-cookie's RFC 6265 parseDate. Prints {"i","ts":epoch-seconds|null}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const tc = require("tough-cookie");
const parseDate = tc.parseDate || tc.Cookie.parseDate;
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const { s } = JSON.parse(l);
  const d = parseDate(s);
  out.push(JSON.stringify({ i, ts: d && !isNaN(d.getTime()) ? Math.floor(d.getTime() / 1000) : null }));
}
process.stdout.write(out.join("\n") + "\n");
