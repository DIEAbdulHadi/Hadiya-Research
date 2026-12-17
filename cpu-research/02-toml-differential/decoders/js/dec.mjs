// Batch TOML decoder for differential testing (JavaScript: smol-toml).
import fs from 'node:fs';
import readline from 'node:readline';
import * as smol from 'smol-toml';
const which = process.argv[2];
const t = (type, value) => ({ type, value });
function tag(v) {
  if (Array.isArray(v)) return v.map(tag);
  if (typeof v === 'string') return t('string', v);
  if (typeof v === 'boolean') return t('bool', String(v));
  if (typeof v === 'bigint') return t('integer', v.toString());
  if (typeof v === 'number') {
    if (Number.isNaN(v)) return t('float', 'nan');
    if (!Number.isFinite(v)) return t('float', v > 0 ? 'inf' : '-inf');
    return t('float', Object.is(v, -0) ? '-0' : String(v));
  }
  if (v instanceof Date) {
    // smol-toml's TomlDate carries flags for the local kinds
    if (v.isDate && v.isDate()) return t('date-local', v.toISOString());
    if (v.isTime && v.isTime()) return t('time-local', v.toISOString());
    if (v.isLocal && v.isLocal()) return t('datetime-local', v.toISOString());
    if (v.isDateTime && v.isDateTime()) return t('datetime', v.toISOString());
    if (v.isDate === true) return t('date-local', v.toISOString());
    return t('datetime?', String(v.toISOString ? v.toISOString() : v));
  }
  if (v && typeof v === 'object') {
    const o = {};
    for (const k of Object.keys(v)) o[k] = tag(v[k]);
    return o;
  }
  return t('UNKNOWN', String(v));
}
const rl = readline.createInterface({ input: process.stdin });
const out = [];
for await (const path of rl) {
  const buf = fs.readFileSync(path);
  let rec = { f: path };
  try {
    const text = new TextDecoder('utf-8', { fatal: true }).decode(buf);
    const v = smol.parse(text, { integersAsBigInt: true });
    rec.ok = true; rec.v = tag(v);
  } catch (e) {
    rec.ok = false; rec.e = String(e && e.message || e).split('\n')[0];
    if (e instanceof RangeError || e instanceof TypeError) rec.jsErr = e.constructor.name;
  }
  out.push(JSON.stringify(rec));
}
process.stdout.write(out.join('\n') + '\n');
