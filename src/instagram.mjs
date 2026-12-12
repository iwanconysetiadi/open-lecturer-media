import { config, hasInstagramAuth } from './config.mjs';
import { GraphError, graphRequest } from './http.mjs';
import { sleep } from './util.mjs';

const VERSION = config.instagramApiVersion;
const API = `${config.instagramApiBase}/${VERSION}`;

export const label = 'Instagram';
export const ready = hasInstagramAuth;

export async function whoAmI() {
  return graphRequest(API, `/${config.instagramUserId}`, {
    params: { fields: 'id,username,account_type', access_token: config.instagramToken },
  });
}

/** Kuota publish Instagram (dihitung per 24 jam bergulir). */
export async function publishingLimit() {
  const res = await graphRequest(API, `/${config.instagramUserId}/content_publishing_limit`, {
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
  const res = await graphRequest(API, `/${config.instagramUserId}/media`, {
    method: 'POST',
    params: { image_url: imageUrl, caption: text, access_token: config.instagramToken },
  });
  if (!res?.id) throw new GraphError(`Gagal membuat container Instagram: ${JSON.stringify(res)}`);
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
  const res = await graphRequest(API, `/${config.instagramUserId}/media_publish`, {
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
    const res = await graphRequest(API, `/${config.instagramUserId}/media`, {
      params: { fields: 'id,permalink,timestamp', limit: 1, access_token: config.instagramToken },
    });
    return res?.data?.[0] ?? null;
  } catch {
    return null;
  }
}

/** Token Instagram (Instagram Login) juga berlaku 60 hari dan bisa diperpanjang. */
export function refreshToken(token = config.instagramToken) {
  return graphRequest('https://graph.instagram.com', '/refresh_access_token', {
    params: { grant_type: 'ig_refresh_token', access_token: token },
  });
}
