import * as instagram from './instagram.mjs';
import * as threads from './threads.mjs';

const ADAPTERS = {
  threads,
  instagram,
};

export function platformsOf(meta = {}) {
  const raw = String(meta.platform ?? 'threads').toLowerCase().trim();
  if (['both', 'dua', 'threads+instagram', 'instagram+threads', 'threads,instagram', 'instagram,threads'].includes(raw)) {
    return ['threads', 'instagram'];
  }
  if (['instagram', 'ig', 'insta'].includes(raw)) return ['instagram'];
  return ['threads'];
}

export function getPlatform(name) {
  const adapter = ADAPTERS[name];
  if (!adapter) throw new Error(`Platform tidak dikenal: ${name}`);
  return adapter;
}

export { ADAPTERS };
