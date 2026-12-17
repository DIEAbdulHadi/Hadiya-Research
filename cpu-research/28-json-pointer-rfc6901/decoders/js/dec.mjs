// JS pointer libs. LIB chosen by argv[2]: "janl" (jsonpointer), "manuel" (json-pointer).
import fs from "node:fs";
const which = process.argv[2];
const janl = (await import("jsonpointer")).default;
const manuel = (await import("json-pointer")).default;
const lines = fs.readFileSync(0, "utf8").split("\n");
const out = [];
for (const line of lines) {
  if (!line.trim()) continue;
  const c = JSON.parse(line);
  const rec = { f: c.f };
  try {
    let v;
    if (which === "janl") v = janl.get(c.doc, c.ptr);
    else v = manuel.get(c.doc, c.ptr);
    if (v === undefined) { rec.ok = false; rec.e = "undefined"; }
    else { rec.ok = true; rec.v = v; }
  } catch (e) { rec.ok = false; rec.e = e.constructor.name; }
  out.push(JSON.stringify(rec));
}
process.stdout.write(out.join("\n") + "\n");
