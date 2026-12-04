import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Pass 2: validate the adjacent asset before creating the destination.
// This module performs no generation, networking, or process execution.
try {
  const output = process.env.MAKEFUN_OUTPUT_DIR;
  if (!output || !output.trim()) {
    throw new Error('MAKEFUN_OUTPUT_DIR must name an output directory');
  }
  const source = fileURLToPath(new URL('./entry.png', import.meta.url));
  if (!statSync(source).isFile()) {
    throw new Error('Adjacent entry.png must be a regular file');
  }
  mkdirSync(output, { recursive: true });
  copyFileSync(source, resolve(output, 'entry.png'));
} catch (error) {
  console.error(`Cannot publish entry.png: ${error instanceof Error ? error.message : String(error)}`);
  process.exitCode = 1;
}
