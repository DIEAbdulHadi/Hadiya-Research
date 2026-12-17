// Usage: node dec.mjs jsonpath-rfc9535|json-p3|jsonjoy < in.jsonl > out.jsonl
// Input: {"id", "q", "doc"}; output: {"id", "values": [...]} or {"id", "invalid": true} or {"id", "err"}
import readline from 'node:readline';
import { query as q9535 } from 'jsonpath-rfc9535';
import { jsonpath } from 'json-p3';
import { JsonPathEval } from '@jsonjoy.com/json-path';
const which = process.argv[2];
const run = {
  'jsonpath-rfc9535': (q, d) => q9535(d, q),
  'json-p3': (q, d) => Array.from(jsonpath.query(q, d)).map((n) => n.value),
  'jsonjoy': (q, d) => JsonPathEval.run(q, d).map((n) => n.data),
}[which];
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const o = JSON.parse(line);
  let r = { id: o.id };
  try { r.values = run(o.q, o.doc); } catch (e) { r.invalid = true; r.msg = String(e).slice(0, 100); }
  process.stdout.write(JSON.stringify(r) + '\n');
}
