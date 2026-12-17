// Resolve hook so Node's built-in type stripping can run a TypeScript source tree whose imports end in ".js".
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
export async function resolve(spec, ctx, next) {
  // extensionless relative imports (babel-style): try .js, then /index.js
  if (spec.startsWith(".") && ctx.parentURL && !/\.[cm]?[jt]s$/.test(spec) && !spec.endsWith(".json")) {
    for (const cand of [spec + ".js", spec + ".ts", spec + "/index.js", spec + "/index.ts"]) {
      const u = new URL(cand, ctx.parentURL);
      if (existsSync(fileURLToPath(u))) return next(u.href, ctx);
    }
  }
  if (spec === "csv-spectrum") return next(new URL("./stubs/csv-spectrum.mjs", import.meta.url).href, ctx);
  if (spec === "d3-dsv" && process.env.D3DSV_SELF) return next("file://" + process.env.D3DSV_SELF, ctx);
  if (spec === "vitest") return next(new URL("./vitest-shim.mjs", import.meta.url).href, ctx);
  if (spec.startsWith(".") && spec.endsWith(".js") && ctx.parentURL) {
    const ts = new URL(spec.slice(0, -3) + ".ts", ctx.parentURL);
    if (existsSync(fileURLToPath(ts))) return next(ts.href, ctx);
  }
  return next(spec, ctx);
}

// Node's type stripping keeps `import { SomeType } from "x"` (without `import type`) and then fails because the
// module has no such export at run time. Rewrite named imports in .ts files as a namespace import plus a
// destructure, so a type-only name just becomes undefined. Re-exports of names are rewritten the same way.
import { readFileSync } from "node:fs";
let n = 0;
export async function load(url, ctx, next) {
  if (!url.endsWith(".ts") || url.includes("/node_modules/")) return next(url, ctx);
  let src = readFileSync(new URL(url), "utf8");
  src = src.replace(/^import\s+(?!type\b)(?:(\w+)\s*,\s*)?\{([^}]*)\}\s*from\s*(['"][^'"]+['"]);?/gm, (m, def, names, from) => {
    const id = `__ns${n++}`;
    const parts = names.split(",").map((s) => s.trim()).filter(Boolean).filter((s) => !s.startsWith("type "))
      .map((s) => s.replace(/\s+as\s+/, ": "));
    return `import * as ${id} from ${from};${def ? ` const ${def} = ${id}.default;` : ""} const { ${parts.join(", ")} } = ${id};`;
  });
  src = src.replace(/^export\s+(?!type\b)\{([^}]*)\}\s*from\s*(['"][^'"]+['"]);?/gm, (m, names, from) => {
    const id = `__ns${n++}`;
    const parts = names.split(",").map((s) => s.trim()).filter(Boolean).filter((s) => !s.startsWith("type "));
    const local = parts.map((s) => { const [a, b] = s.split(/\s+as\s+/); return { a, b: b || a }; });
    return `import * as ${id} from ${from}; ` + local.map(({ a, b }) => `export const ${b} = ${id}.${a};`).join(" ");
  });
  // `import x from './data.json'` needs an import attribute in Node's ESM loader
  src = src.replace(/^(import\s+\w+\s+from\s+(['"])[^'"]+\.json\2)\s*;?$/gm, "$1 with { type: 'json' };");
  return { format: "module-typescript", source: src, shortCircuit: true };
}
