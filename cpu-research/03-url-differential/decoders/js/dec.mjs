// URL decoder for differential testing. Usage: node dec.mjs node|whatwg
import readline from 'node:readline';
import { URL as WURL } from 'whatwg-url';
const U = process.argv[2] === 'whatwg' ? WURL : globalThis.URL;
const F = ['href', 'protocol', 'username', 'password', 'hostname', 'port', 'pathname', 'search', 'hash'];
const out = [];
for await (const line of readline.createInterface({ input: process.stdin })) {
  const { i, b } = JSON.parse(line);
  let rec;
  try { const u = b === null ? new U(i) : new U(i, b); rec = { ok: true }; for (const f of F) rec[f] = u[f]; }
  catch (e) { rec = { ok: false }; }
  out.push(JSON.stringify(rec));
}
process.stdout.write(out.join('\n') + '\n');
