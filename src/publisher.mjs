import { extname } from 'node:path';
import { config } from './config.mjs';
import { hasImage, inspectLocalImage, resolveImageUrl } from './media.mjs';
import { getPlatform, platformsOf } from './platforms.mjs';
import { STATUS, isDue, listPosts, postTimestamp, writePost } from './queue.mjs';
import { byteLength, isoStamp } from './util.mjs';

const LIMITS = {
  threads: { chars: 500, links: 5, needsImage: false, imageFormat: 'JPG atau PNG' },
  instagram: { chars: 2200, links: Infinity, needsImage: true, imageFormat: 'JPEG' },
};

export function validatePost(post) {
  const problems = [];
  const warnings = [];
  const text = (post.text ?? '').trim();
  const platforms = platformsOf(post.meta);

  if (!text) problems.push('teks post kosong');

  if (!post.meta.when) {
    problems.push('field "when" wajib diisi, contoh: 2026-12-15T09:00+07:00');
  } else if (!Number.isFinite(Date.parse(post.meta.when))) {
    problems.push(`field "when" tidak bisa dibaca: ${post.meta.when}`);
  }

  for (const name of platforms) {
    const limit = LIMITS[name];
    if (text.length > limit.chars) {
      problems.push(`teks ${text.length} karakter, batas ${name} ${limit.chars}`);
    }
  }

  const links = (text.match(/https?:\/\/\S+/g) ?? []).length;
  if (links > 5 && platforms.includes('threads')) {
    problems.push(`${links} link dalam satu post, batas Threads 5`);
  }

  if (platforms.includes('threads') && byteLength(text) > 500 && text.length <= 500) {
    warnings.push(`teks ${byteLength(text)} byte UTF-8 — Threads menghitung emoji per byte, bisa ditolak`);
  }

  let imageUrl = null;
  let localImage = null;
  try {
    imageUrl = resolveImageUrl(post.meta.image);
  } catch (err) {
    // Gambar lokal valid tapi belum ada base URL publik: izinkan check/dry-run,
    // tapi publish sungguhan tetap diblokir di publishPost().
    let fileExists = false;
    try {
      fileExists = Boolean(inspectLocalImage(post.meta.image));
    } catch {
      fileExists = false;
    }
    if (!config.mediaBaseUrl && fileExists) {
      warnings.push('MEDIA_BASE_URL kosong — gambar belum bisa diambil Meta sampai diisi');
    } else {
      problems.push(err.message);
    }
  }

  try {
    localImage = inspectLocalImage(post.meta.image);
  } catch (err) {
    problems.push(err.message);
  }

  if (platforms.includes('instagram')) {
    if (!hasImage(post.meta.image)) {
      problems.push('Instagram tidak menerima post teks saja — isi field "image"');
    }

    let ext = localImage?.ext ?? '';
    if (!ext && imageUrl) {
      try {
        ext = extname(new URL(imageUrl).pathname);
      } catch {
        ext = '';
      }
    }
    if (ext && !['.jpg', '.jpeg'].includes(ext.toLowerCase())) {
      problems.push(`Instagram hanya menerima JPEG, gambar ini ${ext}. Simpan ulang sebagai .jpg`);
    }
  }

  return { problems, warnings, imageUrl, platforms };
}

/**
 * Publish ke semua platform yang diminta.
 * Threads : POST /{id}/threads          -> POST /{id}/threads_publish
 * Instagram: POST /{id}/media           -> POST /{id}/media_publish
 */
export async function publishPost(post, { dryRun = false, log = console.log } = {}) {
  const { problems, warnings, imageUrl, platforms } = validatePost(post);
  if (problems.length) throw new Error(problems.join('; '));

  if (!dryRun && hasImage(post.meta.image) && !imageUrl) {
    throw new Error('Gambar tidak bisa diakses publik. Isi MEDIA_BASE_URL di .env atau pakai URL https langsung.');
  }

  for (const warning of warnings) log(`  ! ${warning}`);

  const text = post.text.trim();
  const results = {};

  for (const name of platforms) {
    const adapter = getPlatform(name);

    if (dryRun) {
      results[name] = { dryRun: true };
      log(`  ${adapter.label}: rencana siap (tidak memanggil API)`);
      continue;
    }

    try {
      if (!adapter.ready()) throw new Error(`kredensial ${adapter.label} belum diisi di .env`);

      const quota = await adapter.publishingLimit();
      if (quota.usage >= quota.total) {
        throw new Error(`kuota publish habis (${quota.usage}/${quota.total} per 24 jam)`);
      }
      log(`  ${adapter.label}: kuota ${quota.usage}/${quota.total}`);

      const containerId = await adapter.createContainer({ text, imageUrl, altText: post.meta.alt });
      log(`  ${adapter.label}: container ${containerId}`);

      await adapter.waitForContainer(containerId, {
        onTick: (status) => log(`  ${adapter.label}: ${status}`),
      });

      let mediaId;
      try {
        mediaId = await adapter.publishContainer(containerId);
      } catch (err) {
        const latest = await adapter.latestPost();
        const recent = latest && Date.now() - Date.parse(latest.timestamp ?? 0) < 5 * 60 * 1000;
        if (recent) {
          mediaId = latest.id;
          log(`  ${adapter.label}: publish timeout, tapi post sudah tayang — dianggap sukses`);
        } else {
          throw err;
        }
      }

      const link = await adapter.permalink(mediaId);
      results[name] = { mediaId, permalink: link };
      log(`  ${adapter.label}: tayang ${link ?? mediaId}`);
    } catch (err) {
      err.results = results;
      throw err;
    }
  }

  return { results };
}

function resultPatch(results) {
  const patch = { status: STATUS.POSTED, posted_at: isoStamp(), error: null };
  if (results.threads) {
    patch.threads_post_id = results.threads.mediaId ?? '';
    patch.threads_permalink = results.threads.permalink ?? '';
  }
  if (results.instagram) {
    patch.ig_post_id = results.instagram.mediaId ?? '';
    patch.ig_permalink = results.instagram.permalink ?? '';
  }
  return patch;
}

/** Publish satu post + catat hasilnya ke frontmatter file antrean. */
export async function publishOne(post, { dryRun = false, log = console.log } = {}) {
  try {
    const { results } = await publishPost(post, { dryRun, log });
    if (!dryRun) writePost(post, resultPatch(results));
    return { dryRun, results };
  } catch (err) {
    if (!dryRun) {
      writePost(post, { ...resultPatch(err.results ?? {}), status: STATUS.FAILED, error: String(err.message).slice(0, 300) });
    }
    throw err;
  }
}

/** Publish semua post berstatus "queued" yang jadwalnya sudah lewat. */
export async function runDue({ dryRun = false, log = console.log } = {}) {
  const now = Date.now();
  const posts = listPosts().filter((p) => p.status === STATUS.QUEUED && isDue(p, now));
  const summary = { published: 0, failed: 0, skipped: 0, planned: 0 };

  if (!posts.length) {
    log('Tidak ada post yang jatuh tempo.');
    return summary;
  }

  for (const post of posts) {
    const ts = postTimestamp(post);
    const ageHours = ts ? (now - ts) / 3_600_000 : 0;

    log('');
    log(`> ${post.fileName}`);

    if (ageHours > config.maxPostAgeHours) {
      log(`  [lewati] terlambat ${ageHours.toFixed(1)} jam (batas ${config.maxPostAgeHours} jam)`);
      if (!dryRun) {
        writePost(post, {
          status: STATUS.SKIPPED,
          error: `Terlambat ${ageHours.toFixed(1)} jam, tidak dipublikasikan`,
        });
      }
      summary.skipped += 1;
      continue;
    }

    try {
      const result = await publishOne(post, { dryRun, log: (m) => log(` ${m}`) });
      if (result.dryRun) {
        summary.planned += 1;
        continue;
      }
      summary.published += 1;
    } catch (err) {
      summary.failed += 1;
      log(`  [gagal] ${err.message}`);
      if (err.code || err.subcode) log(`          kode API: ${err.code ?? '-'} / ${err.subcode ?? '-'}`);
    }
  }

  return summary;
}
