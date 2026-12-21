// Check the browser zip path end to end against a local web server.
//   python -X utf8 tools/serve.py
//   node tools/test_zip.mjs <slug> [ko|en] [http://127.0.0.1:8765/]
// Writes .work/.cache-test-<slug>-<lang>.zip.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const slug = process.argv[2];
const lang = process.argv[3] || "ko";
const base = process.argv[4] || "http://127.0.0.1:8765/";
if (!/^[a-z0-9-]+$/.test(slug || "") || !["ko", "en"].includes(lang)) {
  throw new Error("Usage: node tools/test_zip.mjs <slug> [ko|en] [base URL]");
}
const response = await fetch(new URL(`data/items/${slug}.${lang}.json`, base));
if (!response.ok) throw new Error(`Article HTTP ${response.status}`);
const { files } = await response.json();
const page = fs.readFileSync(path.join(root, "dist", "index.html"), "utf8");
const code = page.slice(page.indexOf("// ZIP-BEGIN"), page.indexOf("// ZIP-END"));
const fetchCode = page.slice(page.indexOf("async function fetchFiles"), page.indexOf("async function downloadZip"));
const ctx = { TextEncoder, Blob, Response, CompressionStream, Uint8Array, Uint32Array, DataView, ArrayBuffer, Promise,
  encodeURIComponent, fetch: (u) => fetch(new URL(u, base)) };
vm.createContext(ctx);
vm.runInContext(code + fetchCode + "\nthis.makeZip = makeZip; this.fetchFiles = fetchFiles;", ctx);
const blob = await ctx.makeZip(await ctx.fetchFiles(slug, files));
const out = path.join(root, ".work", `.cache-test-${slug}-${lang}.zip`);
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, Buffer.from(await blob.arrayBuffer()));
console.log(path.relative(root, out), blob.size, files.length + " files");
