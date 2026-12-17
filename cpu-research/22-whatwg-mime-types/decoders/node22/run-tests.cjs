// Run Node's own MIME test files against a copy of lib/internal/mime.js loaded by load.cjs.
// Usage: node run-tests.cjs MIME_JS FIXTURES_DIR TEST_JS...   Prints "pass FILE" or "FAIL FILE: message" per file.
'use strict';
const path = require('path'), Module = require('module'), realUtil = require('util');
const mime = require('./load.cjs')(path.resolve(process.argv[2]));
const fixturesDir = path.resolve(process.argv[3]);
const origLoad = Module._load;
Module._load = function (request) {
  if (request === 'util') return { ...realUtil, MIMEType: mime.MIMEType, MIMEParams: mime.MIMEParams };
  if (request === '../common') return { mustCall: (f) => f || (() => {}), mustNotCall: () => () => { throw new Error('mustNotCall'); } };
  if (request === '../common/fixtures') return { path: (...p) => path.join(fixturesDir, ...p) };
  return origLoad.apply(this, arguments);
};
let failed = 0;
for (const t of process.argv.slice(4)) {
  try { require(path.resolve(t)); console.log('pass ' + path.basename(t)); }
  catch (e) { failed++; console.log('FAIL ' + path.basename(t) + ': ' + String(e.message).split('\n').slice(0, 3).join(' | ')); }
}
process.exitCode = failed ? 1 : 0;
