import { extname } from 'node:path';
import { config } from './config.mjs';
import { imagesOf, inspectLocalImage, resolveImageUrl } from './media.mjs';
import { getPlatform, platformsOf } from './platforms.mjs';
import { STATUS, isDue, listPosts, postTimestamp, writePost } from './queue.mjs';
import { byteLength, isoStamp, sleep } from './util.mjs';

const LIMITS = {
  threads: { chars: 500, links: 5, maxCarousel: 20 },
  instagram: { chars: 2200, links: Infinity, maxCarousel: 10 },
};

/**
 * Thread bernomor: satu file berisi beberapa bagian, dipisah baris `+++`.
 * Aktif hanya jika frontmatter memuat `thread: yes`.
 */
export function threadPartsOf(post) {
  if (String(post.meta?.thread ?? '').toLowerCase() !== 'yes') return null;
  return post.text
    .split(/\r?\n\+\+\+\r?\n/)
    .map((part) => part.trim())
    .filter(Boolean);
}

export function validatePost(post) {
  const problems = [];
  const warnings = [];
  const text = (post.text ?? '').trim();
  const platforms = platformsOf(post.meta);
  const images = imagesOf(post.meta);
  const parts = threadPartsOf(post);
  const topic = String(post.meta.topic ?? '').trim();
  const videoRaw = String(post.meta.video ?? '').trim();
  const video = ['', 'none', 'null', '-', 'tidak'].includes(videoRaw.toLowerCase()) ? '' : videoRaw;

  if (topic) {
    if (topic.length > 50) problems.push(`topic ${topic.length} karakter, batas Threads 50`);
    if (/[.&]/.test(topic)) problems.push('topic tidak boleh memuat titik (.) atau ampersand (&)');
  }

  if (!text) problems.push('teks post kosong');

  let videoUrl = null;
  if (video) {
    if (platforms.length !== 1 || platforms[0] !== 'threads') {
      problems.push('video hanya untuk platform threads');
    }
    if (images.length) problems.push('post video tidak boleh sekaligus memuat gambar');
    if (!/^https?:\/\//i.test(video) && !/\.(mp4|mov)$/i.test(video)) {
      problems.push('video harus berformat .mp4 atau .mov');
    }
    try {
      videoUrl = resolveImageUrl(video);
    } catch (err) {
      problems.push(err.message);
    }
  }

  if (!post.meta.when) {
    problems.push('field "when" wajib diisi, contoh: 2026-12-15T09:00+07:00');
  } else if (!Number.isFinite(Date.parse(post.meta.when))) {
    problems.push(`field "when" tidak bisa dibaca: ${post.meta.when}`);
  }

  if (parts) {
    if (platforms.length !== 1 || platforms[0] !== 'threads') {
      problems.push('thread bernomor hanya untuk platform threads');
    }
    if (images.length > 1 && images.length !== parts.length) {
      problems.push(`thread hanya menerima 1 gambar (bagian pertama) atau ${parts.length} gambar (satu per bagian), ini ${images.length}`);
    }
    if (parts.length < 2) problems.push('thread butuh minimal 2 bagian (pisahkan dengan baris +++)');
    if (parts.length > 20) problems.push(`Threads maksimal 20 bagian per thread (ini ${parts.length})`);
    parts.forEach((part, i) => {
      if (part.length > LIMITS.threads.chars) {
        problems.push(`bagian ${i + 1}: ${part.length} karakter, batas Threads ${LIMITS.threads.chars}`);
      }
    });

    const threadImages = [];
    if (images.length === 1 || images.length === parts.length) {
      for (const name of images) {
        try {
          threadImages.push(resolveImageUrl(name));
        } catch (err) {
          problems.push(err.message);
        }
      }
    }

    return {
      problems,
      warnings,
      imageUrls: threadImages,
      videoUrl,
      platforms,
      imageCount: threadImages.length,
      threadPartCount: parts.length,
    };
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

  const imageUrls = [];
  let missingBase = false;

  for (const image of images) {
    try {
      imageUrls.push(resolveImageUrl(image));
    } catch (err) {
      let fileExists = false;
      try {
        fileExists = Boolean(inspectLocalImage(image));
      } catch {
        fileExists = false;
      }
      if (!config.mediaBaseUrl && fileExists) {
        missingBase = true;
      } else {
        problems.push(err.message);
      }
    }

    // Instagram hanya menerima JPEG
    if (platforms.includes('instagram')) {
      let ext = '';
      try {
        ext = inspectLocalImage(image)?.ext ?? '';
      } catch {
        ext = '';
      }
      if (!ext && /^https?:\/\//i.test(image)) {
        try {
          ext = extname(new URL(image).pathname);
        } catch {
          ext = '';
        }
      }
      if (ext && !['.jpg', '.jpeg'].includes(ext.toLowerCase())) {
        problems.push(`Instagram hanya menerima JPEG, gambar "${image}" berekstensi ${ext}`);
      }
    }
  }

  if (missingBase) {
    warnings.push('MEDIA_BASE_URL kosong — gambar belum bisa diambil Meta sampai diisi');
  }

  if (platforms.includes('instagram')) {
    if (!images.length) problems.push('Instagram tidak menerima post teks saja — isi field "image" atau "images"');
    else if (images.length > LIMITS.instagram.maxCarousel) {
      problems.push(`Instagram maksimal 10 gambar per carousel (ini ${images.length})`);
    }
  }

  if (images.length > 1 && platforms.includes('threads') && images.length > LIMITS.threads.maxCarousel) {
    problems.push(`Threads maksimal 20 gambar per carousel (ini ${images.length})`);
  }

  return { problems, warnings, imageUrls, videoUrl, platforms, imageCount: images.length };
}

async function buildCarousel(adapter, imageUrls, { text, altText, log }) {
  const childIds = [];
  for (let i = 0; i < imageUrls.length; i += 1) {
    childIds.push(
      await adapter.createCarouselItem({ imageUrl: imageUrls[i], altText: i === 0 ? altText : '' }),
    );
    log(`  ${adapter.label}: slide ${i + 1}/${imageUrls.length}`);
  }
  return adapter.createCarousel({ childIds, text });
}

/**
 * Publish ke semua platform yang diminta.
 * Satu gambar  -> container biasa
 * >1 gambar    -> carousel (slide dulu, lalu container induk)
 */
export async function publishPost(post, { dryRun = false, log = console.log } = {}) {
  const { problems, warnings, imageUrls, videoUrl, platforms, imageCount } = validatePost(post);
  if (problems.length) throw new Error(problems.join('; '));

  for (const warning of warnings) log(`  ! ${warning}`);

  if (!dryRun && imageUrls.length !== imageCount) {
    throw new Error('Gambar tidak bisa diakses publik. Isi MEDIA_BASE_URL di .env atau pakai URL https langsung.');
  }

  const text = post.text.trim();
  const results = {};
  const isCarousel = imageUrls.length > 1;
  const parts = threadPartsOf(post);

  // Thread bernomor: bagian pertama tayang, sisanya dibalas berurutan.
  if (parts) {
    const adapter = getPlatform('threads');
    const topicTag = String(post.meta.topic ?? '').trim() || undefined;

    if (dryRun) {
      log(`  Threads: rencana thread ${parts.length} bagian (tidak memanggil API)`);
      return { results: { threads: { dryRun: true, partCount: parts.length } } };
    }

    if (!adapter.ready()) throw new Error('kredensial Threads belum diisi di .env');

    const quota = await adapter.publishingLimit();
    if (quota.usage + parts.length > quota.total) {
      throw new Error(`kuota tidak cukup: sisa ${quota.total - quota.usage}, butuh ${parts.length}`);
    }
    log(`  Threads: kuota ${quota.usage}/${quota.total}, thread ${parts.length} bagian`);

    const ids = [];
    let parent = null;
    const imageFor = (i) => {
      if (imageUrls.length === parts.length) return imageUrls[i];
      if (imageUrls.length === 1 && i === 0) return imageUrls[0];
      return null;
    };
    for (let i = 0; i < parts.length; i += 1) {
      const containerId = await adapter.createContainer({
        text: parts[i],
        imageUrl: imageFor(i),
        videoUrl: i === 0 ? videoUrl : null,
        altText: imageFor(i) ? post.meta.alt : undefined,
        replyToId: parent,
        topicTag,
      });
      await adapter.waitForContainer(containerId, {
        attempts: i === 0 && videoUrl ? 40 : 8,
        delayMs: i === 0 && videoUrl ? 6000 : 8000,
        onTick: (status) => log(`  Threads: bagian ${i + 1} ${status}`),
      });
      const mediaId = await adapter.publishContainer(containerId);
      ids.push(mediaId);
      parent = mediaId;
      log(`  Threads: bagian ${i + 1}/${parts.length} tayang`);
      if (i < parts.length - 1) await sleep(3000);
    }

    const link = await adapter.permalink(ids[0]);
    log(`  Threads: thread tayang ${link ?? ids[0]}`);
    return { results: { threads: { mediaId: ids[0], permalink: link, partIds: ids } } };
  }

  for (const name of platforms) {
    const adapter = getPlatform(name);

    if (dryRun) {
      results[name] = { dryRun: true };
      log(`  ${adapter.label}: rencana ${isCarousel ? `carousel ${imageUrls.length} slide` : imageUrls.length ? '1 gambar' : 'teks'} (tidak memanggil API)`);
      continue;
    }

    try {
      if (!adapter.ready()) throw new Error(`kredensial ${adapter.label} belum diisi di .env`);

      const quota = await adapter.publishingLimit();
      if (quota.usage >= quota.total) {
        throw new Error(`kuota publish habis (${quota.usage}/${quota.total} per 24 jam)`);
      }
      log(`  ${adapter.label}: kuota ${quota.usage}/${quota.total}`);

      const containerId = isCarousel
        ? await buildCarousel(adapter, imageUrls, { text, altText: post.meta.alt, log })
        : await adapter.createContainer({ text, imageUrl: imageUrls[0] ?? null, videoUrl, altText: post.meta.alt, topicTag: post.meta.topic });

      log(`  ${adapter.label}: container ${containerId}`);

      await adapter.waitForContainer(containerId, {
        attempts: videoUrl ? 40 : 8,
        delayMs: videoUrl ? 6000 : 8000,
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
    if (results.threads.partIds) patch.threads_parts = results.threads.partIds.length;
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
