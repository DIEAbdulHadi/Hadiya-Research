// Stand-in for ajv (a joi development dependency I did not install): every JSON Schema check throws, so the few
// joi tests that use it fail the same way with and without my change.
module.exports = class Ajv { constructor() {} compile() { throw new Error("ajv not installed (stand-in)"); } addFormat() {} addKeyword() {} };
