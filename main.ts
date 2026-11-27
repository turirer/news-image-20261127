// news-image-20261127 entrypoint (Node 22, standard library only).
//
// The picture for Friday 27 November 2026 is the entry.png beside this
// file, drawn ahead of time by build_image.py. This program's whole job
// is to check the file really is a PNG and then place an exact copy in
// the output folder the grader reads.
//
// In the grading container that folder is /output; anywhere else the
// MAKEFUN_OUTPUT_DIR variable names the folder instead:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const folder = fileURLToPath(new URL('.', import.meta.url));
const picture = join(folder, 'entry.png');
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const destination = join(targetDir, 'entry.png');

const data = readFileSync(picture);

const startsWithSignature =
  data.length > SIGNATURE.length &&
  SIGNATURE.every((byte, i) => data[i] === byte);
if (!startsWithSignature) {
  throw new Error('entry.png does not begin with the PNG signature');
}

mkdirSync(targetDir, { recursive: true });
writeFileSync(destination, data);

// The judge sees exactly these bytes, so say what was handed over.
console.log(`entry.png (${data.length} bytes) copied to ${destination}`);
