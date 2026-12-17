// Stand-in for the parts of chai's assert API that cbor-x's tests use. Not chai: deep equality is Node's
// isDeepStrictEqual, which is stricter than chai about prototypes, so a few tests can fail here and not in chai.
'use strict';
const util = require('util');
class AssertionError extends Error {}
function fail(msg) { throw new AssertionError(msg || 'assert.fail()'); }
function show(v) { try { return util.inspect(v, { depth: 3, breakLength: Infinity }).slice(0, 200); } catch { return String(v); } }
function ok(c, msg, def) { if (!c) fail(msg ? msg + ': ' + def : def); }
function errorMatches(e, errLike, errMsg) {
  if (errLike === undefined || errLike === null) { if (errMsg === undefined) return true; errLike = errMsg; errMsg = undefined; }
  if (typeof errLike === 'function') {
    if (!(e instanceof errLike)) return false;
    return errMsg === undefined || errorMatches(e, errMsg);
  }
  if (errLike instanceof RegExp) return errLike.test(e && e.message !== undefined ? e.message : String(e));
  if (typeof errLike === 'string') return (e && e.message !== undefined ? e.message : String(e)).includes(errLike);
  if (errLike instanceof Error) return e === errLike;
  return true;
}
const assert = function (v, msg) { ok(v, msg, 'expected truthy, got ' + show(v)); };
Object.assign(assert, {
  ok: (v, m) => ok(v, m, 'expected truthy, got ' + show(v)),
  isOk: (v, m) => ok(v, m, 'expected truthy, got ' + show(v)),
  isNotOk: (v, m) => ok(!v, m, 'expected falsy, got ' + show(v)),
  equal: (a, b, m) => ok(a == b, m, `expected ${show(a)} == ${show(b)}`),
  notEqual: (a, b, m) => ok(a != b, m, `expected ${show(a)} != ${show(b)}`),
  strictEqual: (a, b, m) => ok(a === b || (a !== a && b !== b), m, `expected ${show(a)} === ${show(b)}`),
  notStrictEqual: (a, b, m) => ok(a !== b, m, `expected ${show(a)} !== ${show(b)}`),
  deepEqual: (a, b, m) => ok(util.isDeepStrictEqual(a, b), m, `expected deep equal\n   actual ${show(a)}\n   wanted ${show(b)}`),
  deepStrictEqual: (a, b, m) => ok(util.isDeepStrictEqual(a, b), m, `expected deep equal\n   actual ${show(a)}\n   wanted ${show(b)}`),
  notDeepEqual: (a, b, m) => ok(!util.isDeepStrictEqual(a, b), m, 'expected not deep equal'),
  isTrue: (v, m) => ok(v === true, m, 'expected true, got ' + show(v)),
  isFalse: (v, m) => ok(v === false, m, 'expected false, got ' + show(v)),
  isNull: (v, m) => ok(v === null, m, 'expected null, got ' + show(v)),
  isNotNull: (v, m) => ok(v !== null, m, 'expected not null'),
  isUndefined: (v, m) => ok(v === undefined, m, 'expected undefined, got ' + show(v)),
  isDefined: (v, m) => ok(v !== undefined, m, 'expected defined'),
  isNaN: (v, m) => ok(Number.isNaN(v), m, 'expected NaN, got ' + show(v)),
  isAtMost: (a, b, m) => ok(a <= b, m, `expected ${show(a)} <= ${show(b)}`),
  isBelow: (a, b, m) => ok(a < b, m, `expected ${show(a)} < ${show(b)}`),
  isAbove: (a, b, m) => ok(a > b, m, `expected ${show(a)} > ${show(b)}`),
  instanceOf: (v, C, m) => ok(v instanceof C, m, `expected instance of ${C && C.name}, got ${show(v)}`),
  match: (s, re, m) => ok(re.test(s), m, `expected ${show(s)} to match ${re}`),
  include: (h, n, m) => ok(h.includes(n), m, `expected ${show(h)} to include ${show(n)}`),
  notInclude: (h, n, m) => ok(!h.includes(n), m, `expected ${show(h)} not to include ${show(n)}`),
  fail,
  throws(fn, errLike, errMsg, m) {
    let threw = false, e;
    try { fn(); } catch (x) { threw = true; e = x; }
    ok(threw, typeof errMsg === 'string' && typeof errLike === 'function' ? m : undefined, 'expected function to throw');
    ok(errorMatches(e, errLike, errMsg), undefined, `thrown error ${show(e && e.message)} does not match ${show(errLike)} ${errMsg === undefined ? '' : show(errMsg)}`);
    return e;
  },
  doesNotThrow(fn, a, b, m) { try { fn(); } catch (e) { fail('expected not to throw, threw ' + show(e && e.message)); } },
});
module.exports = { assert, AssertionError, expect: undefined };
module.exports.default = module.exports;
