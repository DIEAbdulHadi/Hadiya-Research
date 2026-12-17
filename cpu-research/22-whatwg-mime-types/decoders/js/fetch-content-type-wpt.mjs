// Run the WPT fetch/content-type/resources/content-types.json cases: each list of Content-Type header values goes on a
// Request and a Response, and the type of the Blob from .blob() must equal the expected MIME type.
// Usage: node fetch-content-type-wpt.mjs content-types.json
import { readFileSync } from "node:fs";
const d = JSON.parse(readFileSync(process.argv[2], "utf8")); let ok = 0;
for (const t of d) {
  for (const C of ["Request", "Response"]) {
    const r = C === "Request" ? new Request("http://x/") : new Response();
    t.contentType.forEach((v) => r.headers.append("Content-Type", v));
    const ty = (await r.blob()).type;
    if (ty === t.mimeType) ok++; else console.log(C, JSON.stringify(t.contentType), "got", JSON.stringify(ty), "want", JSON.stringify(t.mimeType));
  }
}
console.log("pass", ok, "of", 2 * d.length);
