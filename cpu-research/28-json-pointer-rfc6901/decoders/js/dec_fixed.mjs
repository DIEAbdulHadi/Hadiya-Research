import fs from "node:fs";
const janl = (await import("/home/user/t28/fixes/jsonpointer.fixed.js")).default
  || (await import("/home/user/t28/fixes/jsonpointer.fixed.js"));
const get = janl.get || janl.default?.get;
const lines = fs.readFileSync(0,"utf8").split("\n"); const out=[];
for (const line of lines){ if(!line.trim())continue; const c=JSON.parse(line); const rec={f:c.f};
  try{ const v=get(c.doc,c.ptr); if(v===undefined){rec.ok=false;rec.e="undefined";} else {rec.ok=true;rec.v=v;} }
  catch(e){ rec.ok=false; rec.e=e.constructor.name; } out.push(JSON.stringify(rec)); }
process.stdout.write(out.join("\n")+"\n");
