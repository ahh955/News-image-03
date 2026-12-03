import { spawnSync } from 'node:child_process';
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const scriptFolder = dirname(resolve(process.argv[1]));
const render = spawnSync('python3', ['build_image.py'], {
  cwd: scriptFolder,
  stdio: 'inherit',
});
if (render.error) throw render.error;
if (render.status !== 0) process.exit(render.status ?? 1);

const outputFolder = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? 'out');
mkdirSync(outputFolder, { recursive: true });
copyFileSync(resolve(scriptFolder, 'entry.png'), resolve(outputFolder, 'entry.png'));
