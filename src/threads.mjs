import { config, hasThreadsAuth } from './config.mjs';
import { GraphError, graphRequest } from './http.mjs';
import { sleep } from './util.mjs';

const API = 'https://graph.threads.net/v1.0';
const ROOT_API = 'https://graph.threads.net';

export const ThreadsError = GraphError;
export const label = 'Threads';
export const ready = hasThreadsAuth;

export function loginUrl(state = 'openlecturer') {
  if (!config.appId) throw new Error('THREADS_APP_ID belum diisi di .env');
  const params = new URLSearchParams({
    client_id: config.appId,
    redirect_uri: config.redirectUri,
    scope: 'threads_basic,threads_content_publish',
    response_type: 'code',
    state,
  });
  return `${ROOT_API}/oauth/authorize?${params}`;
}

/** Tukar authorization code menjadi short-lived token (1 jam). */
export function exchangeCode(code) {
  return graphRequest(ROOT_API, '/oauth/access_token', {
    params: {
      client_id: config.appId,
      client_secret: config.appSecret,
      grant_type: 'authorization_code',
      redirect_uri: config.redirectUri,
      code,
    },
  });
}

/** Tukar short-lived token menjadi long-lived token (60 hari). */
export function exchangeLongLived(shortToken) {
  return graphRequest(ROOT_API, '/access_token', {
    params: { grant_type: 'th_exchange_token', client_secret: config.appSecret, access_token: shortToken },
  });
}

/** Perpanjang long-lived token, berlaku 60 hari lagi. */
export function refreshLongLived(token = config.token) {
  return graphRequest(ROOT_API, '/refresh_access_token', {
    params: { grant_type: 'th_refresh_token', access_token: token },
  });
}

export async function whoAmI(token = config.token) {
  return graphRequest(API, '/me', {
    params: { fields: 'id,username,threads_profile_picture_url', access_token: token },
  });
}

export async function publishingLimit() {
  const res = await graphRequest(API, `/${config.userId}/threads_publishing_limit`, {
    params: { fields: 'quota_usage,config', access_token: config.token },
  });
  const item = res?.data?.[0] ?? {};
  const total = Number(item.config?.quota_total ?? 250);
  const usage = Number(item.quota_usage ?? 0);
  return {
    usage,
    total,
    durationSeconds: Number(item.config?.quota_duration ?? 86400),
    usedPercent: total ? Math.round((usage / total) * 100) : 0,
  };
}

export async function createContainer({ text, imageUrl, videoUrl, altText, replyToId, topicTag }) {
  const params = {
    media_type: videoUrl ? 'VIDEO' : imageUrl ? 'IMAGE' : 'TEXT',
    text,
    access_token: config.token,
  };
  if (videoUrl) {
    params.video_url = videoUrl;
  }
  if (imageUrl) {
    params.image_url = imageUrl;
    if (altText) params.alt_text = String(altText).slice(0, 1000);
  }
  // Topik: satu tag per post, 1-50 karakter, tanpa titik dan ampersand.
  if (topicTag) params.topic_tag = String(topicTag);
  // Balasan: menyambung post sebelumnya menjadi satu thread.
  if (replyToId) params.reply_to_id = replyToId;
  const res = await graphRequest(API, `/${config.userId}/threads`, { method: 'POST', params });
  if (!res?.id) throw new GraphError(`Gagal membuat container: ${JSON.stringify(res)}`);
  return res.id;
}

/** Satu slide carousel Threads. */
export async function createCarouselItem({ imageUrl, altText }) {
  const params = {
    media_type: 'IMAGE',
    image_url: imageUrl,
    is_carousel_item: 'true',
    access_token: config.token,
  };
  if (altText) params.alt_text = String(altText).slice(0, 1000);
  const res = await graphRequest(API, `/${config.userId}/threads`, { method: 'POST', params });
  if (!res?.id) throw new GraphError(`Gagal membuat slide carousel: ${JSON.stringify(res)}`);
  return res.id;
}

/** Container induk carousel Threads (2-20 slide). */
export async function createCarousel({ childIds, text }) {
  const res = await graphRequest(API, `/${config.userId}/threads`, {
    method: 'POST',
    params: {
      media_type: 'CAROUSEL',
      children: childIds.join(','),
      text,
      access_token: config.token,
    },
  });
  if (!res?.id) throw new GraphError(`Gagal membuat carousel: ${JSON.stringify(res)}`);
  return res.id;
}

export async function waitForContainer(containerId, { attempts = 8, delayMs = 8000, onTick } = {}) {
  for (let i = 1; i <= attempts; i += 1) {
    await sleep(i === 1 ? 5000 : delayMs);
    const res = await graphRequest(API, `/${containerId}`, {
      params: { fields: 'status,error_message', access_token: config.token },
    });
    onTick?.(res?.status, i);
    if (res?.status === 'FINISHED' || res?.status === 'PUBLISHED') return res.status;
    if (res?.status === 'ERROR' || res?.status === 'EXPIRED') {
      throw new GraphError(`Container ${res.status}${res.error_message ? `: ${res.error_message}` : ''}`);
    }
  }
  throw new GraphError('Container tidak selesai diproses (timeout). Pastikan URL gambar bisa diakses publik.');
}

export async function publishContainer(containerId) {
  const res = await graphRequest(API, `/${config.userId}/threads_publish`, {
    method: 'POST',
    params: { creation_id: containerId, access_token: config.token },
  });
  if (!res?.id) throw new GraphError(`Publish gagal: ${JSON.stringify(res)}`);
  return res.id;
}

export async function permalink(postId) {
  try {
    const res = await graphRequest(API, `/${postId}`, {
      params: { fields: 'permalink', access_token: config.token },
    });
    return res?.permalink ?? null;
  } catch {
    return null;
  }
}

export async function latestPost() {
  try {
    const res = await graphRequest(API, `/${config.userId}/threads`, {
      params: { fields: 'id,permalink,timestamp', limit: 1, access_token: config.token },
    });
    return res?.data?.[0] ?? null;
  } catch {
    return null;
  }
}
