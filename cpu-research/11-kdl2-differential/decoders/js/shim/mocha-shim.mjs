// Minimal stand-in for mocha's describe/it so a project's spec file can run without its dev tools.
const tests = []; const stack = [];
globalThis.describe = (name, fn) => { stack.push(name); fn(); stack.pop(); };
globalThis.it = (name, fn) => { tests.push([[...stack, name].join(" > "), fn]); };
process.on("beforeExit", async () => {
  if (globalThis.__ran) return; globalThis.__ran = true;
  let pass = 0; const fails = [];
  for (const [n, fn] of tests) { try { await fn(); pass++; } catch (e) { fails.push(n + " :: " + String(e && e.message || e).slice(0, 120)); } }
  console.log(`${pass} passing, ${fails.length} failing`); for (const f of fails) console.log("  FAIL " + f);
});
