import { existsSync, statSync } from 'node:fs';
import { isAbsolute, relative, resolve } from 'node:path';
import { config, ROOT } from './config.mjs';

const MAX_BYTES = 8 * 1024 * 1024; // batas Threads untuk gambar: 8 MB
const ALLOWED_EXT = new Set(['.jpg', '.jpeg', '.png']);
const NONE_VALUES = new Set(['', 'none', 'null', '-', 'tidak']);

/** True kalau field image benar-benar berisi gambar (bukan kosong / "none"). */
export function hasImage(value) {
  return !NONE_VALUES.has(String(value ?? '').trim().toLowerCase());
}

/**
 * Daftar gambar untuk satu post.
 * `images:` (dipisah koma) untuk carousel, `image:` untuk satu gambar.
 */
export function imagesOf(meta = {}) {
  const raw = String(meta.images ?? '').trim();
  if (raw) {
    return raw
      .split(/[,\n]/)
      .map((s) => s.trim())
      .filter((s) => hasImage(s));
  }
  const single = String(meta.image ?? '').trim();
  return hasImage(single) ? [single] : [];
}

/**
 * Ubah nilai field `image` menjadi URL publik yang bisa dibaca server Meta.
 * - Kosong / none  -> post teks saja
 * - http(s)://...  -> dipakai apa adanya
 * - path lokal     -> digabung dengan MEDIA_BASE_URL
 */
export function resolveImageUrl(image) {
  const value = String(image ?? '').trim();
  if (NONE_VALUES.has(value.toLowerCase())) return null;

  if (/^https?:\/\//i.test(value)) return value;

  if (!config.mediaBaseUrl) {
    throw new Error(
      'Field "image" berisi file lokal, tapi MEDIA_BASE_URL belum diisi di .env.\n' +
        'Threads hanya bisa mengambil gambar dari URL publik. Isi MEDIA_BASE_URL atau gunakan URL lengkap.',
    );
  }

  const base = config.mediaBaseUrl.endsWith('/') ? config.mediaBaseUrl : `${config.mediaBaseUrl}/`;
  const relPath = relative(ROOT, isAbsolute(value) ? value : resolve(ROOT, value))
    .split(/[\\/]/)
    .filter(Boolean)
    .map(encodeURIComponent)
    .join('/');

  return `${base}${relPath}`;
}

/** Validasi file gambar lokal (kalau ada). Melempar error yang bisa dibaca manusia. */
export function inspectLocalImage(image) {
  const value = String(image ?? '').trim();
  if (NONE_VALUES.has(value.toLowerCase()) || /^https?:\/\//i.test(value)) return null;

  const abs = resolve(ROOT, value);
  if (!existsSync(abs)) throw new Error(`File gambar tidak ditemukan: ${value}`);

  const stat = statSync(abs);
  if (!stat.isFile()) throw new Error(`Bukan file: ${value}`);
  if (stat.size > MAX_BYTES) {
    throw new Error(`Gambar ${value} berukuran ${(stat.size / 1024 / 1024).toFixed(1)} MB (maks 8 MB)`);
  }

  const ext = abs.slice(abs.lastIndexOf('.')).toLowerCase();
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error(`Format ${ext} tidak didukung Threads. Gunakan .jpg atau .png`);
  }

  return { path: abs, bytes: stat.size, ext };
}

/** Cek apakah URL gambar benar-benar bisa diakses publik (dipakai oleh `doctor`). */
export async function checkPublicUrl(url) {
  if (!url || typeof url !== 'string') {
    return { ok: false, status: 0, contentType: '', detail: 'URL gambar kosong' };
  }
  try {
    const res = await fetch(url, {
      method: 'GET',
      headers: { range: 'bytes=0-1023' },
      signal: AbortSignal.timeout(15000),
    });
    const type = res.headers.get('content-type') ?? '';
    return {
      ok: res.ok && type.startsWith('image/'),
      status: res.status,
      contentType: type,
      detail: res.ok
        ? type.startsWith('image/')
          ? 'OK'
          : `Content-Type "${type}" bukan gambar (Meta akan menolak)`
        : `HTTP ${res.status}`,
    };
  } catch (err) {
    return { ok: false, status: 0, contentType: '', detail: err.message };
  }
}
