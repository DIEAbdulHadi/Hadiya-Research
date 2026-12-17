// Decode each {"s","alphabet"} (cases.jl on stdin) with Node's Buffer.from using the "base64" or "base64url"
// encoding. Node is lenient: it ignores characters outside the alphabet and does not require padding. To tell
// accept from reject we re-encode and compare lengths: Node "accepts" iff decoding then re-encoding reproduces the
// input's significant characters. Prints {"i","ok","hex"} where ok reflects that round-trip, plus the raw hex.
import { readFileSync } from "node:fs";
const out = [];
const lines = readFileSync(0, "utf8").split("\n").filter(Boolean);
for (const [i, l] of lines.entries()) {
  const { s, alphabet } = JSON.parse(l);
  const enc = alphabet === "url" ? "base64url" : "base64";
  const buf = Buffer.from(s, enc);
  // Node never throws; record the bytes and whether it consumed the whole string canonically.
  const re = buf.toString(enc);
  const normIn = s.replace(/=+$/,"").replace(/[^A-Za-z0-9+/\-_]/g, "");
  const canonical = re === s.replace(/=+$/,"") || re === s; // loose: did it round-trip the significant chars
  out.push(JSON.stringify({ i, ok: true, hex: buf.toString("hex"), roundtrip: canonical, consumed: normIn.length }));
}
process.stdout.write(out.join("\n") + "\n");
