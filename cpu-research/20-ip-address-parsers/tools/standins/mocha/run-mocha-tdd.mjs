// Stand-in for mocha: suite/test/teardown/test.skip (tdd) and describe/it (bdd; before and beforeEach both run once, at their place), this.timeout/this.skip, done callbacks and promises.
// Usage: node run-mocha-tdd.mjs FILE... ; prints one line per test and a total.
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const tests = []; let cur = { name: '', teardown: [] };
class Skip extends Error {}
const ctx = () => ({ timeout() {}, slow() {}, skip() { throw new Skip(); }, retries() {} });
globalThis.suite = function (name, fn) {
  const prev = cur; cur = { name: (prev.name ? prev.name + ' / ' : '') + name, teardown: [] };
  try { fn.call(ctx()); } catch (e) { if (!(e instanceof Skip)) tests.push({ suite: cur.name, name: '(suite body)', fn() { throw e; } }); }
  cur = prev;
};
globalThis.suite.skip = () => {};
// the BDD names map onto the same runner
globalThis.describe = globalThis.suite; globalThis.describe.skip = () => {};
globalThis.test = function (name, fn) { tests.push({ suite: cur.name, name, fn, teardown: cur.teardown }); };
globalThis.test.skip = (name) => tests.push({ suite: cur.name, name, skip: true });
globalThis.test.only = globalThis.test;
globalThis.it = globalThis.test;
globalThis.before = globalThis.beforeEach = (fn) => tests.push({ suite: cur.name, name: '(before)', fn, hidden: true });
globalThis.after = globalThis.afterEach = (fn) => cur.teardown.push(fn);
globalThis.teardown = (fn) => cur.teardown.push(fn);
globalThis.setup = (fn) => tests.push({ suite: cur.name, name: '(setup)', fn, hidden: true });
globalThis.suiteSetup = globalThis.setup;
globalThis.suiteTeardown = (fn) => cur.teardown.push(fn);
function runOne(fn) {
  return new Promise((res, rej) => {
    const c = ctx(); let settled = false;
    const done = (e) => { if (settled) return; settled = true; e ? rej(e) : res(); };
    const timer = setTimeout(() => done(new Error('timed out after 120s')), 120000);
    const fin = (e) => { clearTimeout(timer); done(e); };
    try {
      if (fn.length >= 1) { fn.call(c, (e) => fin(e)); return; }
      const r = fn.call(c);
      if (r && typeof r.then === 'function') r.then(() => fin(), fin); else fin();
    } catch (e) { fin(e); }
  });
}
let pass = 0, failN = 0, skip = 0; const fails = [];
for (const f of process.argv.slice(2)) {
  const before = tests.length;
  const p = resolve(f);
  if (p.endsWith('.cjs')) createRequire(import.meta.url)(p); else await import(pathToFileURL(p).href);
  for (const t of tests.slice(before)) {
    if (t.skip) { skip++; continue; }
    try { await runOne(t.fn); if (!t.hidden) pass++; }
    catch (e) { if (e instanceof Skip) { skip++; continue; } failN++; fails.push(`${f} :: ${t.suite} :: ${t.name} :: ${String(e && e.message).split('\n')[0].slice(0, 160)}`); }
    for (const td of t.teardown || []) { try { await runOne(td); } catch {} }
  }
}
for (const l of fails) console.log('FAIL', l);
console.log(`pass ${pass} fail ${failN} skip ${skip}`);
process.exit(0);
