import { config, hasInstagramAuth } from './config.mjs';
import { GraphError, graphRequest } from './http.mjs';
import { sleep } from './util.mjs';

/**
 * Dua jenis setup Instagram API:
 *  - "unified"   : Business Integration System User token, host graph.facebook.com,
 *                  akun dibaca dari /me/assigned_instagram_accounts (wajib business portfolio)
 *  - "instagram" : Instagram User token 60 hari, host graph.instagram.com
 */
const METHOD = config.instagramLoginMethod === 'instagram' ? 'instagram' : 'unified';
const HOST = METHOD === 'unified' ? 'https://graph.facebook.com' : config.instagramApiBase;
const API = `${HOST}/${config.instagramApiVersion}`;

export const label = 'Instagram';
export const ready = hasInstagramAuth;
export const method = METHOD;
export const canRefresh = METHOD !== 'unified';

let cachedId = config.instagramUserId || '';

/** Unified login kadang tidak memberi user id di .env; ambil dari token. */
export async function resolveUserId() {
  if (cachedId) return cachedId;

  if (METHOD !== 'unified') {
    throw new GraphError('INSTAGRAM_USER_ID belum diisi di .env');
  }

  const res = await graphRequest(API, '/me/assigned_instagram_accounts', {
    params: { fields: 'id,username', access_token: config.instagramToken },
  });
  const accounts = res?.data ?? [];

  if (!accounts.length) {
    throw new GraphError(
      'Token ini tidak punya akses ke akun Instagram mana pun. Tambahkan akun IG sebagai asset di konfigurasi Unified login.',
    );
  }
  if (accounts.length > 1) {
    const list = accounts.map((a) => `  - ${a.username ?? '(tanpa nama)'} = ${a.id}`).join('\n');
    throw new GraphError(
      `Token punya akses ke ${accounts.length} akun Instagram. Isi INSTAGRAM_USER_ID dengan salah satu:\n${list}`,
    );
  }

  cachedId = accounts[0].id;
  return cachedId;
}

export async function whoAmI() {
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}`, {
    params: { fields: 'id,username,name', access_token: config.instagramToken },
  });
  return { ...res, id: res?.id ?? userId };
}

/** Kuota publish Instagram (24 jam bergulir). */
export async function publishingLimit() {
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}/content_publishing_limit`, {
    params: { fields: 'quota_usage,config', access_token: config.instagramToken },
  });
  const item = res?.data?.[0] ?? {};
  const total = Number(item.config?.quota_total ?? 100);
  const usage = Number(item.quota_usage ?? 0);
  return { usage, total, durationSeconds: 86400, usedPercent: total ? Math.round((usage / total) * 100) : 0 };
}

/** Instagram wajib punya media: caption saja tanpa gambar tidak bisa dipublikasikan. */
export async function createContainer({ text, imageUrl }) {
  if (!imageUrl) {
    throw new GraphError('Instagram tidak mendukung post teks saja. Tambahkan field "image".');
  }
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}/media`, {
    method: 'POST',
    params: { image_url: imageUrl, caption: text, access_token: config.instagramToken },
  });
  if (!res?.id) throw new GraphError(`Gagal membuat container Instagram: ${JSON.stringify(res)}`);
  return res.id;
}

/** Satu slide carousel Instagram. */
export async function createCarouselItem({ imageUrl }) {
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}/media`, {
    method: 'POST',
    params: { image_url: imageUrl, is_carousel_item: 'true', access_token: config.instagramToken },
  });
  if (!res?.id) throw new GraphError(`Gagal membuat slide carousel Instagram: ${JSON.stringify(res)}`);
  return res.id;
}

/** Container induk carousel Instagram (2-10 slide). */
export async function createCarousel({ childIds, text }) {
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}/media`, {
    method: 'POST',
    params: { media_type: 'CAROUSEL', children: childIds.join(','), caption: text, access_token: config.instagramToken },
  });
  if (!res?.id) throw new GraphError(`Gagal membuat carousel Instagram: ${JSON.stringify(res)}`);
  return res.id;
}

export async function waitForContainer(containerId, { attempts = 10, delayMs = 6000, onTick } = {}) {
  for (let i = 1; i <= attempts; i += 1) {
    await sleep(i === 1 ? 4000 : delayMs);
    const res = await graphRequest(API, `/${containerId}`, {
      params: { fields: 'status_code,status', access_token: config.instagramToken },
    });
    const status = res?.status_code ?? res?.status;
    onTick?.(status, i);
    if (status === 'FINISHED' || status === 'PUBLISHED') return status;
    if (status === 'ERROR' || status === 'EXPIRED') {
      throw new GraphError(`Container Instagram ${status}. Cek format gambar (harus JPEG) dan rasio 4:5–1.91:1.`);
    }
  }
  throw new GraphError('Container Instagram tidak selesai diproses (timeout).');
}

export async function publishContainer(containerId) {
  const userId = await resolveUserId();
  const res = await graphRequest(API, `/${userId}/media_publish`, {
    method: 'POST',
    params: { creation_id: containerId, access_token: config.instagramToken },
  });
  if (!res?.id) throw new GraphError(`Publish Instagram gagal: ${JSON.stringify(res)}`);
  return res.id;
}

export async function permalink(mediaId) {
  try {
    const res = await graphRequest(API, `/${mediaId}`, {
      params: { fields: 'permalink', access_token: config.instagramToken },
    });
    return res?.permalink ?? null;
  } catch {
    return null;
  }
}

export async function latestPost() {
  try {
    const userId = await resolveUserId();
    const res = await graphRequest(API, `/${userId}/media`, {
      params: { fields: 'id,permalink,timestamp', limit: 1, access_token: config.instagramToken },
    });
    return res?.data?.[0] ?? null;
  } catch {
    return null;
  }
}

/** Hanya untuk setup "instagram" (token 60 hari). Unified login memakai System User token. */
export function refreshToken(token = config.instagramToken) {
  if (METHOD === 'unified') {
    throw new GraphError('Token Unified login tidak diperpanjang lewat endpoint refresh. Atur expiry "Never" saat membuat konfigurasi.');
  }
  return graphRequest('https://graph.instagram.com', '/refresh_access_token', {
    params: { grant_type: 'ig_refresh_token', access_token: token },
  });
}
