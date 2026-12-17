// Stand-in for the parts of ava that node-cbor's CommonJS tests use (ava is a development dependency I did not
// install). Tests run one after another in declaration order, after any test.before hooks; counts print at exit.
'use strict';
const util = require('util');
const tests = [], befores = [];
class Fail extends Error {}
function matches(e, exp) {
  if (!exp) return true;
  if (exp.instanceOf && !(e instanceof exp.instanceOf)) return false;
  if (exp.message !== undefined) {
    const m = e && e.message;
    if (exp.message instanceof RegExp ? !exp.message.test(m) : typeof exp.message === 'function' ? !exp.message(m) : m !== exp.message) return false;
  }
  if (exp.name !== undefined && (!e || e.name !== exp.name)) return false;
  if (exp.code !== undefined && (!e || e.code !== exp.code)) return false;
  return true;
}
function ctx() {
  const c = (ok, msg) => { if (!ok) throw new Fail(msg); };
  const show = (v) => util.inspect(v, { depth: 4, breakLength: Infinity }).slice(0, 200);
  return {
    context: {},
    is: (a, b, m) => c(Object.is(a, b), `${m || 'is'}: ${show(a)} vs ${show(b)}`),
    not: (a, b, m) => c(!Object.is(a, b), m || 'not'),
    deepEqual: (a, b, m) => c(util.isDeepStrictEqual(a, b), `${m || 'deepEqual'}: ${show(a)} vs ${show(b)}`),
    notDeepEqual: (a, b, m) => c(!util.isDeepStrictEqual(a, b), m || 'notDeepEqual'),
    like: (a, b, m) => c(Object.keys(b).every((k) => util.isDeepStrictEqual(a[k], b[k])), m || 'like'),
    true: (a, m) => c(a === true, m || `expected true, got ${show(a)}`),
    false: (a, m) => c(a === false, m || `expected false, got ${show(a)}`),
    truthy: (a, m) => c(!!a, m || `truthy: ${show(a)}`),
    falsy: (a, m) => c(!a, m || `falsy: ${show(a)}`),
    regex: (s, re, m) => c(re.test(s), m || `regex ${re} on ${show(s)}`),
    notRegex: (s, re, m) => c(!re.test(s), m || `notRegex ${re}`),
    throws(fn, exp, m) { let e = null, threw = false; try { fn(); } catch (x) { threw = true; e = x; }
      c(threw, `${m || 'expected a throw'}`); c(matches(e, exp), `${m || 'thrown error does not match'}: ${show(e && e.message)}`); return e; },
    async throwsAsync(p, exp, m) { let e = null, threw = false; try { await (typeof p === 'function' ? p() : p); } catch (x) { threw = true; e = x; }
      c(threw, `${m || 'expected a rejection'}`); c(matches(e, exp), `${m || 'rejection does not match'}: ${show(e && e.message)}`); return e; },
    notThrows: (fn, m) => { try { fn(); } catch (x) { c(false, `${m || 'notThrows'}: ${x.message}`); } },
    async notThrowsAsync(p, m) { try { await (typeof p === 'function' ? p() : p); } catch (x) { c(false, `${m || 'notThrowsAsync'}: ${x.message}`); } },
    pass() {}, fail: (m) => c(false, m || 'fail'), plan() {}, log() {}, timeout() {}, teardown() {},
  };
}
function test(name, fn) { tests.push({ name, fn }); }
test.serial = test;
test.skip = (name) => tests.push({ name, skip: true });
test.todo = (name) => tests.push({ name, skip: true });
test.failing = (name) => tests.push({ name, skip: true });
test.before = (fn) => befores.push(fn);
test.after = () => {};
test.after.always = () => {};
test.beforeEach = () => {};
test.afterEach = () => {};
let started = false;
async function run() {
  let pass = 0, fail = 0, skip = 0; const fails = [];
  const shared = {};
  for (const b of befores) { const t = ctx(); t.context = shared; try { await b(t); } catch (e) { fails.push('before hook: ' + e.message); fail++; } }
  for (const t of tests) {
    if (t.skip) { skip++; continue; }
    const x = ctx(); x.context = shared;
    try { await t.fn(x); pass++; } catch (e) { fail++; fails.push(`${t.name}: ${String(e && e.message).split('\n')[0].slice(0, 200)}`); }
  }
  console.log(`${pass} passed, ${fail} failed, ${skip} skipped`); for (const f of fails) console.log('  FAIL', f);
}
process.on('beforeExit', () => { if (!started) { started = true; run(); } });
module.exports = test;
module.exports.default = test;
