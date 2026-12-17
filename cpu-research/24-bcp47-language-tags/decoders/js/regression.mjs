// Regression test for the empty-subtag fix in language-tags. It mirrors the valid()/invalid() assertions from the
// library's own test/src/TagTest.js (read, not run, since that suite needs mocha and runs the cloned repo) and adds
// the empty-subtag cases the fix is about. Usage: node regression.mjs before|after  (exit non-zero on any failure).
import assert from "node:assert";
const which = process.argv[2];
import { fileURLToPath } from "node:url"; import { dirname, join } from "node:path";
const HERE = dirname(fileURLToPath(import.meta.url));
const { default: Tag } = await import(join(HERE, `language-tags-${which}`, "Tag.js"));
const valid = (t) => new Tag(t).valid();
let fail = 0;
const expect = (t, want, why) => { const got = valid(t); if (got !== want) { fail++; console.log(`  ${why}: ${JSON.stringify(t)} valid()=${got}, expected ${want}`); } };
// From the library's own tests: these must stay the same before and after the fix.
for (const t of ["en", "en-GB", "gsw", "de-CH", "en-x-whatever", "en-x-more-than-eight-chars"]) expect(t, true, "library-valid");
for (const t of ["zzz", "zzz-Latn", "en-Lzzz", "IQ-Arab", "419", "GB-en", "en-en", "ko-en", "en-001-gb", "gb-001",
                 "en-asp-bog", "arb-Latn-Cyrl", "ca-valencia-valencia", "en-x-morethaneightchars", "en-Latn", "en-GB-Latn", "mo", "en-NT"]) expect(t, false, "library-invalid");
// The fix: a tag with an empty subtag (leading, trailing or double hyphen) is not valid, and is not silently truncated.
const EMPTY = ["en--US", "en-", "en-US-", "-en", "de--1996", "en-GB--oed", "en-US--x-foo", "en---US", "en-US--gb"];
for (const t of EMPTY) expect(t, which === "after" ? false : valid(t), "empty-subtag");  // only assert the fixed state for "after"
if (which === "after") console.log(`empty-subtag cases now rejected: ${EMPTY.filter((t) => valid(t) === false).length}/${EMPTY.length}`);
console.log(`${which}: ${fail === 0 ? "all assertions pass" : fail + " FAILED"}`);
process.exit(fail ? 1 : 0);
