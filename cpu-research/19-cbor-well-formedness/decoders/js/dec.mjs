// Decode each case (cases.jl on stdin) with one JS library: cbor-x (decode), cbor (decodeFirstSync with
// extendedResults off), cborg (decode). Prints {"i", "ok", "v" | "e"}.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module"; import { inspect } from "node:util";
const require = createRequire(import.meta.url); const which = process.argv[2]; let dec;
if (which === "cbor-x") { const src = process.env.CBORX_SRC; const { decode } = src && src.endsWith(".js") ? await import(src) : require(src || "cbor-x"); dec = (b) => decode(b); }
else if (which === "cbor") { const cbor = require(process.env.CBOR_SRC || "cbor"); dec = (b) => cbor.decodeFirstSync(b, { required: true }); }
else if (which === "cborg") { const { decode } = await import(process.env.CBORG_SRC || "cborg"); dec = (b) => decode(b); }
else throw new Error("unknown " + which);
readFileSync(0, "utf8").split("\n").filter(Boolean).forEach((l, i) => {
  const c = JSON.parse(l); let rec;
  try { rec = { i, ok: true, v: inspect(dec(Buffer.from(c.hex, "hex")), { depth: 3, breakLength: Infinity }).slice(0, 120) }; }
  catch (e) { rec = { i, ok: false, e: (e instanceof RangeError ? "CRASH " : "") + String(e && e.message || e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
});
