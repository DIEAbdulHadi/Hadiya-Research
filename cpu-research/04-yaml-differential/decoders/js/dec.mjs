// YAML decoder for differential testing (JavaScript: eemeli/yaml, YAML 1.2 core schema).
import fs from 'node:fs';
import readline from 'node:readline';
import { parseAllDocuments } from 'yaml';
function norm(v) {
  if (v instanceof Map) return { map: [...v.entries()].map(([k, x]) => [norm(k), norm(x)]) };
  if (Array.isArray(v)) return v.map(norm);
  if (typeof v === 'string') return v;
  if (v !== null && typeof v === 'object') return { map: Object.entries(v).map(([k, x]) => [k, norm(x)]) };
  return '!' + (v === null ? 'NoneType' : typeof v) + ':' + String(v);
}
const out = [];
for await (const path of readline.createInterface({ input: process.stdin })) {
  const rec = { f: path };
  try {
    const docs = parseAllDocuments(fs.readFileSync(path, 'utf8'), { uniqueKeys: true });
    const errs = (Array.isArray(docs) ? docs : [docs]).flatMap(d => d.errors || []);
    if (errs.length) throw new Error(errs[0].message.split('\n')[0]);
    rec.v = docs.map(d => norm(d.toJS({ mapAsMap: true, maxAliasCount: -1 }))); rec.ok = true;
  } catch (e) { rec.ok = false; rec.e = String(e.message || e).slice(0, 100); if (!(e instanceof Error) || e instanceof RangeError || e instanceof TypeError) rec.crash = true; }
  out.push(JSON.stringify(rec));
}
process.stdout.write(out.join('\n') + '\n');
