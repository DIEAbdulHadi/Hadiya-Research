// Load a copy of Node's lib/internal/mime.js outside Node core, with stand-ins for the few primordials and the one
// error it uses, so that the v22 parser can be run before and after a patch without rebuilding Node.
'use strict';
const fs = require('fs');
class ERR_INVALID_MIME_SYNTAX extends TypeError {
  constructor(production, str, invalidIndex) {
    super(`The MIME syntax for a ${production} in "${str}" is invalid` + (invalidIndex !== -1 ? ` at ${invalidIndex}` : ''));
    this.code = 'ERR_INVALID_MIME_SYNTAX';
    this.name = 'TypeError [ERR_INVALID_MIME_SYNTAX]';
  }
}
const primordials = {
  FunctionPrototypeCall: (f, t, ...a) => f.call(t, ...a), ObjectDefineProperty: Object.defineProperty,
  RegExpPrototypeExec: (r, s) => r.exec(s), SafeMap: Map, SafeStringPrototypeSearch: (s, r) => s.search(r),
  StringPrototypeCharAt: (s, i) => s.charAt(i), StringPrototypeIndexOf: (s, x, i) => s.indexOf(x, i),
  StringPrototypeSlice: (s, a, b) => s.slice(a, b), StringPrototypeToLowerCase: (s) => s.toLowerCase(),
  SymbolIterator: Symbol.iterator,
};
module.exports = function loadMime(file) {
  const m = { exports: {} };
  const req = (id) => { if (id === 'internal/errors') return { codes: { ERR_INVALID_MIME_SYNTAX } }; throw new Error('unexpected require ' + id); };
  new Function('primordials', 'require', 'module', 'exports', fs.readFileSync(file, 'utf8'))(primordials, req, m, m.exports);
  return m.exports;
};
