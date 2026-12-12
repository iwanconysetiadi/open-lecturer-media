#!/usr/bin/env node
/**
 * Membuat gambar contoh 1080x1350 (rasio 4:5, aman untuk Threads & Instagram)
 * tanpa dependency apa pun. Jalankan: node scripts/buat-gambar-contoh.mjs
 */
import { deflateSync } from 'node:zlib';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = resolve(ROOT, 'media/contoh.png');

const W = 1080;
const H = 1350;

const CRC_TABLE = (() => {
  const table = new Int32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c;
  }
  return table;
})();

function crc32(buffer) {
  let c = -1;
  for (const byte of buffer) c = CRC_TABLE[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ -1) >>> 0;
}

function chunk(type, data) {
  const length = Buffer.alloc(4);
  length.writeUInt32BE(data.length);
  const name = Buffer.from(type, 'ascii');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([name, data])));
  return Buffer.concat([length, name, data, crc]);
}

const raw = Buffer.alloc((W * 3 + 1) * H);
const MARGIN = 64;

for (let y = 0; y < H; y += 1) {
  const rowStart = y * (W * 3 + 1);
  raw[rowStart] = 0; // filter: none

  for (let x = 0; x < W; x += 1) {
    const i = rowStart + 1 + x * 3;

    // Gradien vertikal navy -> indigo
    const t = y / H;
    let r = Math.round(11 + t * 32);
    let g = Math.round(16 + t * 40);
    let b = Math.round(32 + t * 96);

    // Bingkai tipis
    const inFrame = x >= MARGIN && x < W - MARGIN && y >= MARGIN && y < H - MARGIN;
    const onBorder =
      inFrame &&
      (x < MARGIN + 4 || x >= W - MARGIN - 4 || y < MARGIN + 4 || y >= H - MARGIN - 4);

    if (onBorder) {
      r = 236;
      g = 240;
      b = 255;
    }

    raw[i] = r;
    raw[i + 1] = g;
    raw[i + 2] = b;
  }
}

const ihdr = Buffer.alloc(13);
ihdr.writeUInt32BE(W, 0);
ihdr.writeUInt32BE(H, 4);
ihdr[8] = 8; // bit depth
ihdr[9] = 2; // color type RGB
ihdr[10] = 0;
ihdr[11] = 0;
ihdr[12] = 0;

const png = Buffer.concat([
  Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
  chunk('IHDR', ihdr),
  chunk('IDAT', deflateSync(raw, { level: 9 })),
  chunk('IEND', Buffer.alloc(0)),
]);

mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, png);
console.log(`Dibuat: ${OUT} (${W}x${H}, ${(png.length / 1024).toFixed(1)} KB)`);
