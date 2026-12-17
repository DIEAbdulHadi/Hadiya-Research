// Parse each string (cases.jl on stdin) with one JS library. Prints {"i", "ok", "b", "s"} or {"i", "ok": false, "e"}.
// node-net (net.isIP) and is-ip only say yes or no; the others also give the address bytes and their text form.
import { readFileSync } from "node:fs"; import net from "node:net"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const which = process.argv[2]; let f;
const hex = (a) => Buffer.from(a).toString("hex");
if (which === "node-net") f = (s) => { if (!net.isIP(s)) throw new Error("not an IP"); return {}; };
else if (which === "is-ip") { const { isIP } = await import("is-ip"); f = (s) => { if (!isIP(s)) throw new Error("not an IP"); return {}; }; }
else if (which === "ipaddr.js") { const ipaddr = require(process.env.IPADDR_SRC || "ipaddr.js");
  f = (s) => { const a = ipaddr.parse(s); return { b: hex(a.toByteArray()), s: a.toString() }; }; }
else if (which === "ipaddr.js-isValid") { const ipaddr = require(process.env.IPADDR_SRC || "ipaddr.js");
  f = (s) => { if (!ipaddr.isValid(s)) throw new Error("not valid"); const a = ipaddr.parse(s); return { b: hex(a.toByteArray()), s: a.toString() }; }; }
else if (which === "ip-address") { const { Address4, Address6 } = await import(process.env.IPADDRESS_SRC || "ip-address");
  f = (s) => { if (s.includes(":")) { const a = new Address6(s); return { b: hex(a.toByteArray().map((x) => x & 255)).padStart(32, "0"), s: a.correctForm() }; }
    const a = new Address4(s); return { b: hex(a.toArray()), s: a.correctForm() }; }; }
else if (which === "ip") { const ip = require(process.env.IP_SRC || "ip");
  f = (s) => { if (!ip.isV4Format(s) && !ip.isV6Format(s)) throw new Error("not an IP"); const b = ip.toBuffer(s); return { b: hex(b), s: ip.toString(b) }; }; }
else throw new Error("unknown " + which);
readFileSync(0, "utf8").split("\n").filter(Boolean).forEach((l, i) => {
  const s = JSON.parse(l).s; let rec;
  try { rec = { i, ok: true, ...f(s) }; } catch (e) { rec = { i, ok: false, e: String(e && e.message || e).slice(0, 160) }; }
  process.stdout.write(JSON.stringify(rec) + "\n");
});
