import { config } from './config.mjs';
import { sleep } from './util.mjs';

export class GraphError extends Error {
  constructor(message, info = {}) {
    super(message);
    this.name = 'GraphError';
    this.status = info.status;
    this.code = info.code;
    this.subcode = info.subcode;
    this.type = info.type;
    this.payload = info.payload;
    this.retryable = info.retryable;
  }
}

/**
 * Pemanggil Graph API generik (dipakai Threads dan Instagram).
 * Melempar GraphError dengan pesan asli dari Meta supaya mudah didiagnosis.
 */
export async function graphRequest(baseUrl, path, { method = 'GET', params = {}, retries = 2 } = {}) {
  const target = new URL(path.startsWith('http') ? path : `${baseUrl}${path}`);
  let body;

  if (method === 'GET') {
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null && v !== '') target.searchParams.set(k, v);
    }
  } else {
    body = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null) body.set(k, String(v));
    }
  }

  for (let attempt = 0; ; attempt += 1) {
    let res;
    try {
      res = await fetch(target, {
        method,
        body,
        headers: method === 'GET' ? undefined : { 'content-type': 'application/x-www-form-urlencoded' },
        signal: AbortSignal.timeout(config.timeoutMs),
      });
    } catch (err) {
      if (attempt < retries) {
        await sleep(1500 * (attempt + 1));
        continue;
      }
      throw new GraphError(`Tidak bisa menghubungi ${target.host}: ${err.message}`, { retryable: true });
    }

    const json = await res.json().catch(() => ({}));
    if (res.ok) return json;

    const apiError = json?.error ?? {};
    const error = new GraphError(apiError.message ?? `HTTP ${res.status} ${res.statusText}`, {
      status: res.status,
      code: apiError.code,
      subcode: apiError.error_subcode,
      type: apiError.type ?? apiError.error_user_msg,
      payload: json,
      retryable: res.status === 429 || res.status >= 500,
    });

    if (error.retryable && attempt < retries) {
      await sleep(2000 * (attempt + 1));
      continue;
    }
    throw error;
  }
}
