// Like dec.mjs undici-blob, but with the Headers and Response classes of an undici package (UNDICI_PKG = its path),
// to test undici releases apart from the copy bundled in Node.
import { readFileSync } from "node:fs";
const { Headers, Response } = await import(process.env.UNDICI_PKG);
const out = [];
for (const [i, l] of readFileSync(0, "utf8").split("\n").filter(Boolean).entries()) {
  const s = JSON.parse(l).s;
  let r;
  try { let h; try { h = new Headers({ "content-type": s }); } catch (e) { r = "REFUSED"; }
        if (r === undefined) r = (await new Response("x", { headers: h }).blob()).type;
        out.push(JSON.stringify({ i, ok: true, s: r })); }
  catch (e) { out.push(JSON.stringify({ i, ok: false, e: String(e && e.message || e).slice(0, 160) })); }
}
process.stdout.write(out.join("\n") + "\n");
