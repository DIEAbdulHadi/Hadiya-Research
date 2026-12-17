// Stand-in for @hapi/lab: collects tests, runs them in order with before/after hooks, prints counts at exit.
const tests = []; const stack = []; let hooks = { before: [], after: [], beforeEach: [], afterEach: [] };
const ctx = { tests, hooks };
function describe(name, opts, fn) {
  if (typeof opts === "function") fn = opts;
  stack.push(name); const saved = hooks; hooks = { before: [], after: [], beforeEach: [...saved.beforeEach], afterEach: [...saved.afterEach] };
  const start = tests.length; fn(); const mine = hooks;
  if (mine.before.length || mine.after.length) {
    const first = tests[start], last = tests[tests.length - 1];
    if (first) first.pre = [...(first.pre || []), ...mine.before];
    if (last) last.post = [...mine.after, ...(last.post || [])];
  }
  hooks = saved; stack.pop();
}
function it(name, opts, fn) {
  if (typeof opts === "function") fn = opts;
  if (opts && opts.skip) { tests.push({ name, skip: true }); return; }
  const be = [...hooks.beforeEach], ae = [...hooks.afterEach];
  tests.push({ name: [...stack, name].join(" > "), fn: async () => { for (const h of be) await h(); try { await fn({ note() {} }); } finally { for (const h of ae) await h(); } } });
}
it.skip = (name) => tests.push({ name, skip: true });
describe.skip = () => {};
let scheduled = false;
exports.script = function () {
  if (!scheduled) { scheduled = true; setImmediate(run); }
  return { describe, it, test: it, experiment: describe, before: (f) => hooks.before.push(f), after: (f) => hooks.after.push(f), beforeEach: (f) => hooks.beforeEach.push(f), afterEach: (f) => hooks.afterEach.push(f) };
};
async function run() {
  let pass = 0, fail = 0, skip = 0; const fails = [];
  for (const t of tests) {
    for (const h of t.pre || []) await h();
    if (t.skip) skip++;
    else { try { await t.fn(); pass++; } catch (e) { fail++; fails.push(`${t.name}: ${String(e && e.message).slice(0, 160)}`); } }
    for (const h of t.post || []) await h();
  }
  console.log(`${pass} passed, ${fail} failed, ${skip} skipped`); for (const f of fails) console.log("  FAIL", f);
}
