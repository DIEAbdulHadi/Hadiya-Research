import { defineConfig } from 'astro/config';
// Static pages with the same file names as the plain build (results.html, problem-01.html, ...), so every link keeps working.
export default defineConfig({ site: 'https://research.dieabdulhadi.com', output: 'static', build: { format: 'file' } });
