// Usage: node dec.js < in.jsonl > out.jsonl   (node-semver, strict mode)
const semver = require('semver');
const rl = require('readline').createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line) return;
  const o = JSON.parse(line);
  let r = { id: o.id };
  try {
    if (o.op === 'parse') {
      const v = semver.parse(o.v, { loose: false });
      r.ok = v !== null;
      if (v) r.norm = [String(v.major), String(v.minor), String(v.patch), v.prerelease.map(String), v.build.map(String)];
    } else {
      const a = semver.parse(o.a), b = semver.parse(o.b);
      r.c = (a && b) ? semver.compare(a, b) : null;
    }
  } catch (e) { r.err = String(e).slice(0, 120); }
  process.stdout.write(JSON.stringify(r) + '\n');
});
