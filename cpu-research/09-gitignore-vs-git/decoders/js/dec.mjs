// Usage: node dec.mjs < cases.jsonl > out.jsonl   (the "ignore" package, used by eslint and prettier)
// Same rule as the other harnesses: parents first, then the path itself; directories get a trailing "/".
import readline from 'node:readline';
import ignore from 'ignore';
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const c = JSON.parse(line); const r = { id: c.id };
  try {
    const ig = ignore({ ignorecase: false }).add(c.lines.join('\n') + '\n'); // git on Linux is case-sensitive
    const ign = (p, d) => ig.ignores(d ? p + '/' : p);
    r.ignored = c.paths.map((e) => {
      const parts = e.p.split('/');
      for (let k = 1; k < parts.length; k++) if (ign(parts.slice(0, k).join('/'), true)) return true;
      return ign(e.p, e.dir);
    });
  } catch (e) { r.error = String(e).slice(0, 100); }
  process.stdout.write(JSON.stringify(r) + '\n');
}
