// A small stand-in for the parts of jasmine that fast-json-patch's core specs use (jasmine is one of its
// development dependencies, which I did not install). Tests run in order; run() prints the counts.
import assert from "node:assert";
import { isDeepStrictEqual, inspect } from "node:util";
const tests = []; const stack = []; let snapshotsUnchecked = 0;
const hooks = { before: [], after: [] };
export function describe(name, fn) { stack.push(name); const saved = { before: [...hooks.before], after: [...hooks.after] }; fn(); hooks.before = saved.before; hooks.after = saved.after; stack.pop(); }
export function beforeEach(fn) { hooks.before.push(fn); }
export function afterEach(fn) { hooks.after.push(fn); }
describe.skipIf = (c) => (name, fn) => { if (!c) describe(name, fn); };
describe.for = (cases) => (name, fn) => { for (const c of cases) describe(`${name} ${inspect(c)}`, () => fn(c)); };
export function it(name, fn) { const b = [...hooks.before], a = [...hooks.after]; tests.push({ name: [...stack, name].join(" > "), fn: async () => { for (const h of b) await h(); try { await fn(); } finally { for (const h of a) await h(); } } }); }
it.skipIf = (c) => (name, fn) => { if (!c) it(name, fn); else tests.push({ name, skip: true }); };
it.each = (cases) => (name, fn) => { for (const c of cases) { const args = Array.isArray(c) ? c : [c]; it(name.replace(/%s/, () => String(args[0])), () => fn(...args)); } };
describe.each = (cases) => (name, fn) => { for (const c of cases) { const args = Array.isArray(c) ? c : [c]; describe(name.replace(/%s/, () => String(args[0])), () => fn(...args)); } };
export const test = it;
const ANY = Symbol("anything");
function looseEqual(a, b) {
  // vitest's toEqual: Dates by time, arrays and objects by their own enumerable keys (undefined values ignored,
  // prototypes ignored), everything else with Object.is
  if (b && b[ANY]) return a !== null && a !== undefined;
  if (a instanceof Date && b instanceof Date) return a.getTime() === b.getTime();
  if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((x, i) => looseEqual(x, b[i]));
  if (a && b && typeof a === "object" && typeof b === "object") {
    if (a instanceof Date || b instanceof Date) return false;
    const ka = Object.keys(a).filter((k) => a[k] !== undefined), kb = Object.keys(b).filter((k) => b[k] !== undefined);
    return ka.length === kb.length && ka.every((k) => Object.prototype.hasOwnProperty.call(b, k) && looseEqual(a[k], b[k]));
  }
  return Object.is(a, b);
}
function matchers(actual, neg) {
  const check = (ok, msg) => { if (ok === neg) throw new assert.AssertionError({ message: (neg ? "not: " : "") + msg }); };
  return {
    toBe: (e) => check(Object.is(actual, e), `expected ${inspect(actual)} to be ${inspect(e)}`),
    toStrictEqual: (e) => check(isDeepStrictEqual(actual, e), `expected ${inspect(actual)} to strictly equal ${inspect(e)}`),
    toEqual: (e) => check(looseEqual(actual, e), `expected ${inspect(actual)} to equal ${inspect(e)}`),
    toHaveProperty: (k, v) => check(actual != null && (typeof k === "string" ? k.split(".") : k).reduce((o, x) => (o != null && x in Object(o)) ? o[x] : (o = undefined, undefined), actual) !== undefined && (v === undefined || isDeepStrictEqual((typeof k === "string" ? k.split(".") : k).reduce((o, x) => o[x], actual), v)), `expected property ${inspect(k)}`),
    toBeInstanceOf: (c) => check(actual instanceof c, `expected instance of ${c && c.name}`),
    toBeDefined: () => check(actual !== undefined, `expected defined`),
    toBeTruthy: () => check(!!actual, `expected ${inspect(actual)} to be truthy`),
    toBeFalsy: () => check(!actual, `expected ${inspect(actual)} to be falsy`),
    toBeUndefined: () => check(actual === undefined, `expected undefined`),
    toBeNull: () => check(actual === null, `expected null`),
    toBeGreaterThan: (n) => check(actual > n, `expected ${actual} > ${n}`),
    toBeLessThan: (n) => check(actual < n, `expected ${actual} < ${n}`),
    toMatchInlineSnapshot: () => { snapshotsUnchecked++; },
    toContain: (e) => check(actual.includes(e), `expected ${inspect(actual)} to contain ${inspect(e)}`),
    toThrowError: (e) => matchers(actual, neg).toThrow(e),
    toThrow: (e) => {
      let err = null; try { actual(); } catch (x) { err = x; }
      let ok = err !== null;
      if (ok && e !== undefined) {
        if (typeof e === "function") ok = err instanceof e;
        else if (e instanceof RegExp) ok = e.test(String(err && err.message));
        else if (typeof e === "string") ok = String(err && err.message).includes(e);
      }
      check(ok, `expected function to throw ${e ? inspect(e) : ""}, got ${err ? inspect(err.message) : "no error"}`);
    },
  };
}
export function expect(actual) { const m = matchers(actual, false); m.not = matchers(actual, true); m.withContext = () => m; return m; }
expect.anything = () => ({ [ANY]: true });
export async function run() {
  let pass = 0, fail = 0, skip = 0; const fails = [];
  for (const t of tests) {
    if (t.skip) { skip++; continue; }
    try { await t.fn(); pass++; } catch (e) { fail++; fails.push(`${t.name}: ${String(e.message).slice(0, 160)}`); }
  }
  console.log(`${pass} passed, ${fail} failed, ${skip} skipped` + (snapshotsUnchecked ? ` (${snapshotsUnchecked} inline snapshots not compared)` : "")); for (const f of fails) console.log("  FAIL", f);
}

// vitest globals mode
const fnMock = () => { const f = (...a) => { f.mock.calls.push(a); }; f.mock = { calls: [] }; return f; };
const jest = { fn: fnMock, genMockFunction: fnMock };
Object.assign(globalThis, { describe, it, test, expect, beforeEach, afterEach, jest });
