// Usage: node dec.mjs structured-headers|structured-field-values < cases.jsonl > out.jsonl
// Parses the field lines (joined with ", ") and writes the result in the test suite's JSON form,
// plus the library's serialisation of what it parsed. JavaScript has one number type, so integers
// and decimals cannot be told apart here (the scorer compares these two libraries loosely).
import readline from 'node:readline';
import * as sh from 'structured-headers';
// SFV_JXCK_SRC can point at a checkout of structured-field-values to test it instead of the npm release.
const sv = await import(process.env.SFV_JXCK_SRC ? 'file://' + process.env.SFV_JXCK_SRC + '/index.js' : 'structured-field-values');
const B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
function b32(bytes) {
  let bits = 0, val = 0, out = '';
  for (const b of bytes) { val = (val << 8) | b; bits += 8; while (bits >= 5) { out += B32[(val >>> (bits - 5)) & 31]; bits -= 5; } }
  if (bits > 0) out += B32[(val << (5 - bits)) & 31];
  while (out.length % 8) out += '=';
  return out;
}
const which = process.argv[2];
function bareSH(v) {
  if (v instanceof sh.Token) return { __type: 'token', value: v.toString() };
  if (v instanceof sh.DisplayString) return { __type: 'displaystring', value: v.toString() };
  if (v instanceof ArrayBuffer) return { __type: 'binary', value: b32(new Uint8Array(v)) };
  if (v instanceof Date) return { __type: 'date', value: Math.round(v.getTime() / 1000) };
  return v;
}
const paramsSH = (m) => [...m].map(([k, v]) => [k, bareSH(v)]);
const memberSH = (m) => Array.isArray(m[0]) ? [m[0].map((i) => [bareSH(i[0]), paramsSH(i[1])]), paramsSH(m[1])] : [bareSH(m[0]), paramsSH(m[1])];
function bareSV(v) {
  if (typeof v === 'symbol') return { __type: 'token', value: v.description };
  if (v instanceof Uint8Array) return { __type: 'binary', value: b32(v) };
  if (v instanceof Date) return { __type: 'date', value: Math.round(v.getTime() / 1000) };
  return v;
}
const paramsSV = (p) => p ? Object.entries(p).map(([k, v]) => [k, bareSV(v)]) : [];
const memberSV = (m) => Array.isArray(m.value) ? [m.value.map((i) => [bareSV(i.value), paramsSV(i.params)]), paramsSV(m.params)] : [bareSV(m.value), paramsSV(m.params)];
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const c = JSON.parse(line); const r = { id: c.id };
  const raw = c.raw.join(', ');
  try {
    let parsed;
    if (which === 'structured-headers') {
      if (c.type === 'item') { parsed = sh.parseItem(raw); r.value = memberSH(parsed); }
      else if (c.type === 'list') { parsed = sh.parseList(raw); r.value = parsed.map(memberSH); }
      else { parsed = sh.parseDictionary(raw); r.value = [...parsed].map(([k, m]) => [k, memberSH(m)]); }
      try { r.ser = c.type === 'item' ? sh.serializeItem(parsed) : c.type === 'list' ? sh.serializeList(parsed) : sh.serializeDictionary(parsed); } catch (e) { r.ser_error = String(e).slice(0, 60); }
    } else {
      if (c.type === 'item') { parsed = sv.decodeItem(raw); r.value = memberSV(parsed); }
      else if (c.type === 'list') { parsed = sv.decodeList(raw); r.value = parsed.map(memberSV); }
      else { parsed = sv.decodeDict(raw); r.value = Object.entries(parsed).map(([k, m]) => [k, memberSV(m)]); }
      try { r.ser = c.type === 'item' ? sv.encodeItem(parsed) : c.type === 'list' ? sv.encodeList(parsed) : sv.encodeDict(parsed); } catch (e) { r.ser_error = String(e).slice(0, 60); }
    }
  } catch (e) { delete r.value; r.fail = String(e).slice(0, 80); }
  process.stdout.write(JSON.stringify(r) + '\n');
}
