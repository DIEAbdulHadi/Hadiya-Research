// Markdown renderers for differential testing.
// Usage: node dec.mjs commonmark|markdown-it|micromark|marked < in.jsonl > out.jsonl
// Input lines: {"id":..., "md":"..."}; output lines: {"id":..., "html":"..."} or {"id":..., "err":"..."}
import readline from 'node:readline';
import * as commonmark from 'commonmark';
import MarkdownIt from 'markdown-it';
import { micromark } from 'micromark';
import { marked } from 'marked';

const which = process.argv[2];
let render;
if (which === 'commonmark') {
  const reader = new commonmark.Parser();
  const writer = new commonmark.HtmlRenderer();
  render = (s) => writer.render(reader.parse(s));
} else if (which === 'markdown-it') {
  const md = new MarkdownIt('commonmark');
  render = (s) => md.render(s);
} else if (which === 'micromark') {
  render = (s) => micromark(s, { allowDangerousHtml: true, allowDangerousProtocol: true });
} else if (which === 'marked') {
  render = (s) => marked.parse(s, { gfm: false, async: false });
} else {
  throw new Error('unknown renderer ' + which);
}
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const { id, md } = JSON.parse(line);
  let out;
  try { out = { id, html: render(md) }; } catch (e) { out = { id, err: String(e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(out) + '\n');
}
