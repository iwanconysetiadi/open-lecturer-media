#!/usr/bin/env node
/**
 * Hapus post Threads berdasarkan id.
 * Dipakai untuk membersihkan thread yang salah sebelum diposting ulang.
 *
 *   node scripts/hapus-thread.mjs 18351804055266236 17888268480525190 ...
 *
 * Post dihapus berurutan dari belakang, dengan jeda, supaya tidak kena limit.
 */
import { readFileSync } from 'node:fs';

const env = Object.fromEntries(
  readFileSync(new URL('../.env', import.meta.url), 'utf8')
    .split(/\r?\n/)
    .filter((line) => line.includes('=') && !line.trim().startsWith('#'))
    .map((line) => {
      const i = line.indexOf('=');
      return [line.slice(0, i).trim(), line.slice(i + 1).trim()];
    }),
);

const token = env.THREADS_ACCESS_TOKEN;
if (!token) throw new Error('THREADS_ACCESS_TOKEN kosong di .env');

const ids = process.argv.slice(2);
if (!ids.length) throw new Error('Sebutkan minimal satu id post Threads.');

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

for (const id of ids) {
  const url = `https://graph.threads.net/v1.0/${id}?access_token=${encodeURIComponent(token)}`;
  const res = await fetch(url, { method: 'DELETE' });
  const body = await res.text();
  console.log(`${id} -> ${res.status} ${body.slice(0, 200)}`);
  if (res.status >= 400) process.exitCode = 1;
  await sleep(1500);
}
