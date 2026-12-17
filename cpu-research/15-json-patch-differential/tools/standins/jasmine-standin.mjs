// Usage: node jasmine-standin.mjs SPEC.mjs [SPEC.mjs ...]  (run from the package root)
import { run } from "./expect-shim.mjs";
import path from "node:path";
import { pathToFileURL } from "node:url";
for (const f of process.argv.slice(2)) await import(pathToFileURL(path.resolve(f)).href);
await run();
