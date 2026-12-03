import { copyFile, mkdir, stat } from "node:fs/promises";
import path from "node:path";

// News-image 3 Dec 2026 ("Bold Flux" v2): the finished newspaper image is
// already built and stored in this repo as entry.png. This entrypoint only
// copies it into the grader output directory. It runs no Python and writes
// nothing into the bot directory, which is read-only in the grader.

const botDir = process.env.MAKEFUN_BOT_DIR ?? ".";
const outDir = process.env.MAKEFUN_OUTPUT_DIR;

if (!outDir) {
  throw new Error("MAKEFUN_OUTPUT_DIR is not set");
}

const source = path.join(botDir, "entry.png");
const target = path.join(outDir, "entry.png");

const info = await stat(source);
if (!info.isFile()) {
  throw new Error(`entry.png is not a file: ${source}`);
}

await mkdir(outDir, { recursive: true });
await copyFile(source, target);

const copied = await stat(target);
if (copied.size !== info.size) {
  throw new Error(`entry.png copy incomplete: ${copied.size} of ${info.size} bytes`);
}
console.log(`Copied entry.png (${info.size} bytes) to ${target}`);
