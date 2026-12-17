// Parse each string (cases.jl on stdin: {"s"}) with one JS implementation of the WHATWG MIME type rules.
// whatwg-mimetype: MIMEType.parse(s) and serialize. node-util: Node's util.MIMEType. undici-blob: the type of the Blob
// that fetch's Response.blob() returns for a Content-Type header of s (the Fetch "extract a MIME type" steps).
// Prints {"i", "ok", "s"} (s is null for failure) or {"i", "ok": false, "e"} when the call throws.
import { readFileSync } from "node:fs"; import util from "node:util";
const which = process.argv[2]; let f;
if (which === "whatwg-mimetype") { const { MIMEType } = await import(process.env.WHATWG_MIMETYPE_SRC || "whatwg-mimetype");
  f = async (s) => { const m = MIMEType.parse(s); return m === null ? null : m.toString(); }; }
else if (which === "node-util") f = async (s) => { let m; try { m = new util.MIMEType(s); } catch (e) { if (e && e.code === "ERR_INVALID_MIME_SYNTAX") return null; throw e; } return m.toString(); };
else if (which === "undici-blob") f = async (s) => { let h; try { h = new Headers({ "content-type": s }); } catch (e) { return "REFUSED"; } return (await new Response("x", { headers: h }).blob()).type; };
else throw new Error("unknown " + which);
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const s = JSON.parse(l).s;
  try { out.push(JSON.stringify({ i, ok: true, s: await f(s) })); } catch (e) { out.push(JSON.stringify({ i, ok: false, e: String(e && e.message || e).slice(0, 160) })); }
}
process.stdout.write(out.join("\n") + "\n");
