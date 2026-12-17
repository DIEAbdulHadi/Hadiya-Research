// Usage: node --experimental-transform-types --no-warnings --import <this dir>/register.mjs run-ava.mjs TEST.ts ...
import { run } from "./ava-shim.mjs";
import path from "node:path"; import { pathToFileURL } from "node:url";
for (const f of process.argv.slice(2)) await import(pathToFileURL(path.resolve(f)).href);
await run();
