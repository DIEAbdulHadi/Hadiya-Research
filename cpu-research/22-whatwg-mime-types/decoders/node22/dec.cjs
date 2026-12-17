// Parse each case (cases.jl on stdin, {"s"}) with a copy of Node's lib/internal/mime.js loaded by load.cjs.
// Same output as ../js/dec.mjs node-util. Usage: node dec.cjs MIME_JS < cases.jl
'use strict';
const fs = require('fs'), path = require('path');
const { MIMEType } = require('./load.cjs')(path.resolve(process.argv[2]));
const out = fs.readFileSync(0, 'utf8').split('\n').filter(Boolean).map((l, i) => {
  const s = JSON.parse(l).s; let o;
  try { o = new MIMEType(s).toString(); } catch (e) { if (e.code !== 'ERR_INVALID_MIME_SYNTAX') return JSON.stringify({ i, ok: false, e: String(e.message).slice(0, 160) }); o = null; }
  return JSON.stringify({ i, ok: true, s: o });
});
process.stdout.write(out.join('\n') + '\n');
