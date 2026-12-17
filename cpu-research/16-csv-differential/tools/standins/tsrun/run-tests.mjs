// Usage: node --experimental-transform-types --no-warnings --import ./register.mjs run-tests.mjs TEST_FILE...
import { pathToFileURL } from "node:url";
import path from "node:path";
await import("./vitest-shim.mjs");  // set the globals first
for (const f of process.argv.slice(2)) await import(pathToFileURL(path.resolve(f)).href);
const { run } = await import("./vitest-shim.mjs");
await run();
