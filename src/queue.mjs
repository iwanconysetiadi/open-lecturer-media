import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';
import { QUEUE_DIR } from './config.mjs';

export const STATUS = {
  QUEUED: 'queued',
  DRAFT: 'draft',
  POSTED: 'posted',
  FAILED: 'failed',
  SKIPPED: 'skipped',
};

const FRONTMATTER = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/;

function unquote(value) {
  const v = value.trim();
  const quoted = (v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"));
  return quoted && v.length >= 2 ? v.slice(1, -1) : v;
}

function parseFrontmatter(block) {
  const meta = {};
  for (const raw of block.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const idx = line.indexOf(':');
    if (idx === -1) continue;
    const key = line.slice(0, idx).trim();
    if (!key) continue;
    meta[key] = unquote(line.slice(idx + 1));
  }
  return meta;
}

export function readPost(file) {
  const abs = resolve(file);
  if (!existsSync(abs)) throw new Error(`File tidak ditemukan: ${file}`);

  const raw = readFileSync(abs, 'utf8').replace(/^\uFEFF/, '');
  const match = raw.match(FRONTMATTER);
  if (!match) {
    throw new Error(`${basename(abs)}: blok frontmatter (--- ... ---) tidak ditemukan di awal file`);
  }

  const meta = parseFrontmatter(match[1]);
  return {
    file: abs,
    fileName: basename(abs),
    meta,
    text: match[2].replace(/^\s*\n/, '').replace(/\s+$/, ''),
    status: (meta.status || STATUS.QUEUED).toLowerCase(),
  };
}

/** Tulis ulang file: frontmatter + teks. Urutan key dipertahankan. Nilai null menghapus key. */
export function writePost(post, metaPatch = {}) {
  const meta = { ...post.meta };
  for (const [key, value] of Object.entries(metaPatch)) {
    if (value === null) delete meta[key];
    else meta[key] = value;
  }
  const block = Object.entries(meta)
    .filter(([, v]) => v !== undefined && v !== null)
    .map(([k, v]) => `${k}: ${v}`)
    .join('\n');
  writeFileSync(post.file, `---\n${block}\n---\n\n${post.text.trim()}\n`, 'utf8');
  post.meta = meta;
  if (meta.status) post.status = String(meta.status).toLowerCase();
}

/** Semua file .md di folder queue/, diurutkan menurut `when`. File berawalan _ diabaikan. */
export function listPosts() {
  if (!existsSync(QUEUE_DIR)) return [];
  return readdirSync(QUEUE_DIR)
    .filter((f) => extname(f).toLowerCase() === '.md' && !f.startsWith('_'))
    .map((f) => {
      try {
        return { ...readPost(join(QUEUE_DIR, f)), error: null };
      } catch (err) {
        return { file: join(QUEUE_DIR, f), fileName: f, meta: {}, text: '', status: 'invalid', error: err.message };
      }
    })
    .sort((a, b) => {
      const ta = Date.parse(a.meta.when ?? '') || Number.MAX_SAFE_INTEGER;
      const tb = Date.parse(b.meta.when ?? '') || Number.MAX_SAFE_INTEGER;
      return ta - tb;
    });
}

export function isDue(post, now = Date.now()) {
  const when = Date.parse(post.meta.when ?? '');
  if (!Number.isFinite(when)) return false;
  return when <= now;
}

export function postTimestamp(post) {
  const when = Date.parse(post.meta.when ?? '');
  return Number.isFinite(when) ? when : null;
}
