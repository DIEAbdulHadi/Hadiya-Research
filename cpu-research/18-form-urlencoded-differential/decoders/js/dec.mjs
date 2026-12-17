// Parse each query string (cases.jl on stdin) with one JS library. Prints {"i", "ok", "pairs" | "map" | "e"}:
// "pairs" for libraries that keep order, "map" (name -> list of values) for libraries that return an object.
// Usage: node dec.mjs node-usp|whatwg-url|query-string|fast-querystring|qs|node-querystring
import { readFileSync } from "node:fs"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2]; let run;
const toMap = (o) => { const m = {}; for (const k of Object.keys(o)) { const v = o[k]; m[k] = (Array.isArray(v) ? v : [v]).map((x) => x === null ? "" : String(x)); } return { map: m }; };
// The URLSearchParams constructor drops one leading "?" (as the standard says), so give it one more
const usp = (U, q) => [...new U(q.startsWith("?") ? "?" + q : q)];
if (which === "node-usp") run = (q) => ({ pairs: usp(URLSearchParams, q) });
else if (which === "whatwg-url") { const { URLSearchParams: U } = require(process.env.WHATWGURL_SRC || "whatwg-url"); run = (q) => ({ pairs: usp(U, q) }); }
else if (which === "query-string") { const qs = await import(process.env.QUERYSTRING_SRC || "query-string"); run = (q) => toMap(qs.default.parse(q, { decode: true, sort: false, parseNumbers: false, parseBooleans: false, arrayFormat: "none" })); }
else if (which === "fast-querystring") { const fq = require(process.env.FQS_SRC || "fast-querystring"); run = (q) => toMap(fq.parse(q)); }
else if (which === "qs") { const qs = require(process.env.QS_SRC || "qs"); run = (q) => toMap(qs.parse(q, { depth: 0, parseArrays: false, allowPrototypes: true, plainObjects: true, duplicates: "combine", parameterLimit: Infinity, ignoreQueryPrefix: false })); }
else if (which === "node-querystring") { const nq = require("node:querystring"); run = (q) => toMap(nq.parse(q, "&", "=", { maxKeys: 0 })); }
else throw new Error("unknown " + which);
readFileSync(0, "utf8").split("\n").filter(Boolean).forEach((l, i) => {
  let rec; try { rec = { i, ok: true, ...run(JSON.parse(l).q) }; } catch (e) { rec = { i, ok: false, e: String(e && e.message || e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
});
