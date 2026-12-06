// news-image-20261206 entry (Node 22, standard library only, no network).
//
// The front page for Sunday 6 December 2026 is drawn by generate_entry.py
// into entry.png beside this file. This program copies those exact bytes to
// /output/entry.png (MAKEFUN_OUTPUT_DIR stands in for /output locally) and
// refuses, loudly, to ship a picture outside the gate's limits instead of
// silently copying a file the gate would reject.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

const source = new URL('./entry.png', import.meta.url);
const bytes = readFileSync(source);

// PNG signature + IHDR width/height, read straight from the header bytes.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng =
  bytes.length >= 24 && PNG_SIGNATURE.every((value, index) => bytes[index] === value);
if (!isPng) {
  throw new Error('entry.png is not a PNG file');
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  throw new Error(`entry.png is ${width}x${height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
}
if (statSync(source).size > MAX_BYTES) {
  throw new Error(`entry.png is over the ${MAX_BYTES}-byte cap`);
}

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outputDir, { recursive: true });
copyFileSync(source, join(outputDir, 'entry.png'));
console.log(`entry.png: ${width}x${height}, ${bytes.length} bytes -> ${join(outputDir, 'entry.png')}`);
