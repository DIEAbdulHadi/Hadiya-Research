// Stand-in for @hapi/code's expect(): the assertions joi's tests use.
const assert = require("node:assert"); const util = require("node:util");
function deepEq(a, b, shallow) {
  if (shallow) return Object.is(a, b);
  try { assert.deepStrictEqual(normalize(a), normalize(b)); return true; } catch { return false; }
}
function normalize(v) {  // code's equal() ignores prototypes of plain objects
  if (Array.isArray(v)) return v.map(normalize);
  if (v && typeof v === "object" && !(v instanceof Date) && !(v instanceof RegExp) && !(v instanceof Error) && !Buffer.isBuffer(v) && !(v instanceof Map) && !(v instanceof Set)) {
    const o = {}; for (const k of Object.keys(v)) o[k] = normalize(v[k]); return o;
  }
  return v;
}
exports.expect = function (actual) {
  let neg = false, shallow = false;
  const ok = (c, msg) => { if (!!c === neg) throw new assert.AssertionError({ message: (neg ? "not " : "") + msg }); };
  const chain = {};
  for (const w of ["to", "be", "an", "a", "have", "and", "been", "in", "part", "include"].filter((x) => x !== "include")) Object.defineProperty(chain, w, { get: () => chain });
  Object.defineProperty(chain, "not", { get: () => { neg = !neg; return chain; } });
  Object.defineProperty(chain, "shallow", { get: () => { shallow = true; return chain; } });
  chain.equal = chain.equals = (e) => ok(deepEq(actual, e, shallow), `expected ${util.inspect(actual, { depth: 4 })} to equal ${util.inspect(e, { depth: 4 })}`);
  chain.exist = chain.exists = () => ok(actual !== null && actual !== undefined, `expected ${util.inspect(actual)} to exist`);
  chain.true = () => ok(actual === true, `expected true`); chain.false = () => ok(actual === false, `expected false`);
  chain.null = () => ok(actual === null, `expected null`); chain.undefined = () => ok(actual === undefined, `expected undefined`);
  chain.length = (n) => ok(actual.length === n, `expected length ${n}, got ${actual && actual.length}`);
  chain.error = (type, msg) => { const isErr = actual instanceof Error && (typeof type !== "function" || actual instanceof type); const m = typeof type === "string" || type instanceof RegExp ? type : msg; ok(isErr && (m === undefined || (m instanceof RegExp ? m.test(actual.message) : actual.message === m)), `expected error ${m || ""}, got ${actual && actual.message}`); };
  chain.throw = chain.throws = (type, msg) => { let err = null; try { actual(); } catch (e) { err = e; } const m = typeof type === "string" || type instanceof RegExp ? type : msg; ok(err && (m === undefined || (m instanceof RegExp ? m.test(err.message) : err.message === m)), `expected throw ${m || ""}, got ${err ? err.message : "none"}`); return err; };
  chain.instanceof = chain.instanceOf = (c) => ok(actual instanceof c, `expected instance of ${c.name}`);
  chain.include = chain.includes = chain.contain = chain.contains = (x) => ok(typeof actual === "string" ? actual.includes(x) : Array.isArray(actual) ? (Array.isArray(x) ? x.every((y) => actual.some((a) => deepEq(a, y))) : actual.some((a) => deepEq(a, x))) : Object.keys(x).every((k) => deepEq(actual[k], x[k])), `expected to include ${util.inspect(x)}`);
  chain.match = (r) => ok(r.test(actual), `expected to match ${r}`);
  chain.above = chain.greaterThan = (n) => ok(actual > n, `expected > ${n}`); chain.below = chain.lessThan = (n) => ok(actual < n, `expected < ${n}`);
  chain.empty = () => ok(actual.length === 0 || (actual && typeof actual === "object" && Object.keys(actual).length === 0), `expected empty`);
  chain.function = () => ok(typeof actual === "function", `expected function`); chain.object = () => ok(actual !== null && typeof actual === "object", `expected object`);
  chain.string = () => ok(typeof actual === "string", `expected string`); chain.number = () => ok(typeof actual === "number", `expected number`);
  chain.date = () => ok(actual instanceof Date, `expected date`); chain.array = () => ok(Array.isArray(actual), `expected array`);
  chain.reject = chain.rejects = async (type, msg) => { let err = null; try { await actual; } catch (e) { err = e; } const m = typeof type === "string" || type instanceof RegExp ? type : msg; ok(err && (m === undefined || (m instanceof RegExp ? m.test(err.message) : err.message === m)), `expected rejection ${m || ""}`); return err; };
  return chain;
};
exports.fail = (m) => { throw new assert.AssertionError({ message: m }); };
exports.settings = {};
