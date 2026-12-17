// A small stand-in for the parts of ava that rfc6902's tests use (ava is one of its development dependencies,
// which I did not install). Tests run in the order they are declared; run() prints the counts.
import { isDeepStrictEqual, inspect } from "node:util";
const tests = [];
class Fail extends Error {}
function ctx() {
  const c = (ok, msg) => { if (!ok) throw new Fail(msg); };
  return {
    deepEqual: (a, b, m) => c(isDeepStrictEqual(a, b), `${m || "deepEqual"}: ${inspect(a, { depth: 4 })} vs ${inspect(b, { depth: 4 })}`),
    notDeepEqual: (a, b, m) => c(!isDeepStrictEqual(a, b), m || "notDeepEqual"),
    is: (a, b, m) => c(Object.is(a, b), `${m || "is"}: ${inspect(a)} vs ${inspect(b)}`),
    not: (a, b, m) => c(!Object.is(a, b), m || "not"),
    true: (a, m) => c(a === true, m || `expected true, got ${inspect(a)}`),
    false: (a, m) => c(a === false, m || `expected false, got ${inspect(a)}`),
    truthy: (a, m) => c(!!a, m || "truthy"),
    falsy: (a, m) => c(!a, m || "falsy"),
    regex: (s, re, m) => c(re.test(s), m || `regex ${re}`),
    throws: (fn, exp, m) => { let e = null; try { fn(); } catch (x) { e = x; } c(e !== null, m || "expected a throw");
      if (exp && exp.message !== undefined) c(exp.message instanceof RegExp ? exp.message.test(e.message) : e.message === exp.message, "throw message");
      if (exp && exp.instanceOf) c(e instanceof exp.instanceOf, "throw instanceOf"); return e; },
    notThrows: (fn, m) => { try { fn(); } catch (x) { c(false, `${m || "notThrows"}: ${x.message}`); } },
    pass: () => {}, fail: (m) => c(false, m || "fail"), plan: () => {}, log: () => {},
  };
}
export default function test(name, fn) { tests.push({ name, fn }); }
test.skip = (name) => tests.push({ name, skip: true });
test.todo = (name) => tests.push({ name, skip: true });
export async function run() {
  let pass = 0, fail = 0, skip = 0; const fails = [];
  for (const t of tests) { if (t.skip) { skip++; continue; } try { await t.fn(ctx()); pass++; } catch (e) { fail++; fails.push(`${t.name}: ${String(e.message).slice(0, 200)}`); } }
  console.log(`${pass} passed, ${fail} failed, ${skip} skipped`); for (const f of fails) console.log("  FAIL", f);
}
