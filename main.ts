// News-image 20261203 — entrypoint.
//
// The finished picture (Thursday 3 December 2026) already lives in this
// repository as entry.png. This program's only job is to hand a copy of
// it to the grader, at <output-dir>/entry.png.

import { copyFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

// Where the grader wants the picture: the kit hands the destination over
// through MAKEFUN_OUTPUT_DIR (see "Grade locally" in RULES.txt). When the
// variable is missing, assume the container's /output directory.
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

// entry.png sits at the repository root, next to this file — work the path
// out from this file's own location instead of trusting the working dir.
const repoRoot = dirname(fileURLToPath(import.meta.url));
const picture = resolve(repoRoot, "entry.png");
const target = resolve(outDir, "entry.png");

await mkdir(outDir, { recursive: true });
await copyFile(picture, target);
console.log(`Wrote ${target}`);
