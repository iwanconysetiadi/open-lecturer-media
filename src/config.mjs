import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const QUEUE_DIR = resolve(ROOT, 'queue');
export const ENV_FILE = resolve(ROOT, '.env');

function loadDotEnv() {
  if (!existsSync(ENV_FILE)) return;
  for (const raw of readFileSync(ENV_FILE, 'utf8').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const eq = line.indexOf('=');
    if (eq === -1) continue;
    const key = line.slice(0, eq).trim();
    let value = line.slice(eq + 1).trim();
    const quoted =
      (value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"));
    if (quoted && value.length >= 2) value = value.slice(1, -1);
    if (!(key in process.env)) process.env[key] = value;
  }
}

loadDotEnv();

const num = (value, fallback) => {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
};

export const config = {
  // Threads
  userId: process.env.THREADS_USER_ID?.trim() ?? '',
  token: process.env.THREADS_ACCESS_TOKEN?.trim() ?? '',
  tokenExpiresAt: process.env.THREADS_TOKEN_EXPIRES_AT?.trim() ?? '',
  appId: process.env.THREADS_APP_ID?.trim() ?? '',
  appSecret: process.env.THREADS_APP_SECRET?.trim() ?? '',
  redirectUri: process.env.THREADS_REDIRECT_URI?.trim() || 'https://localhost:8721/callback',

  // Instagram
  instagramUserId: process.env.INSTAGRAM_USER_ID?.trim() ?? '',
  instagramToken: process.env.INSTAGRAM_ACCESS_TOKEN?.trim() ?? '',
  instagramTokenExpiresAt: process.env.INSTAGRAM_TOKEN_EXPIRES_AT?.trim() ?? '',
  instagramLoginMethod: (process.env.INSTAGRAM_LOGIN_METHOD?.trim() || 'unified').toLowerCase(),
  instagramApiBase: process.env.INSTAGRAM_API_BASE?.trim() || 'https://graph.instagram.com',
  instagramApiVersion: process.env.INSTAGRAM_API_VERSION?.trim() || 'v26.0',

  // Media & perilaku
  mediaBaseUrl: process.env.MEDIA_BASE_URL?.trim() ?? '',
  maxPostAgeHours: num(process.env.MAX_POST_AGE_HOURS, 24),
  dryRun: process.env.DRY_RUN === '1',
  timeoutMs: num(process.env.HTTP_TIMEOUT_MS, 30000),
};

export function hasThreadsAuth() {
  return Boolean(config.userId && config.token);
}

export function hasInstagramAuth() {
  if (!config.instagramToken) return false;
  // Unified login tidak memerlukan INSTAGRAM_USER_ID (dibaca dari token).
  if (config.instagramLoginMethod === 'unified') return true;
  return Boolean(config.instagramUserId);
}

export function requireThreadsAuth() {
  const missing = [];
  if (!config.userId) missing.push('THREADS_USER_ID');
  if (!config.token) missing.push('THREADS_ACCESS_TOKEN');
  if (missing.length) {
    throw new Error(`Kredensial Threads belum lengkap: ${missing.join(', ')}. Jalankan "npm run doctor".`);
  }
}

export function requireInstagramAuth() {
  const missing = [];
  if (!config.instagramUserId) missing.push('INSTAGRAM_USER_ID');
  if (!config.instagramToken) missing.push('INSTAGRAM_ACCESS_TOKEN');
  if (missing.length) {
    throw new Error(`Kredensial Instagram belum lengkap: ${missing.join(', ')}. Jalankan "npm run doctor".`);
  }
}

/** Tulis / perbarui beberapa kunci di .env tanpa menghapus komentar yang ada. */
export function saveEnv(patch) {
  const entries = new Map(Object.entries(patch));
  let lines = existsSync(ENV_FILE) ? readFileSync(ENV_FILE, 'utf8').split(/\r?\n/) : [];
  if (!lines.length) lines = ['# Dibuat otomatis oleh src/cli.mjs', ''];

  const seen = new Set();
  const next = lines.map((raw) => {
    const match = raw.match(/^\s*([A-Z0-9_]+)\s*=/);
    if (!match) return raw;
    const key = match[1];
    if (!entries.has(key)) return raw;
    seen.add(key);
    return `${key}=${entries.get(key)}`;
  });

  for (const [key, value] of entries) {
    if (!seen.has(key)) next.push(`${key}=${value}`);
  }

  writeFileSync(ENV_FILE, `${next.join('\r\n').replace(/\r\n+$/, '')}\r\n`, 'utf8');
}
