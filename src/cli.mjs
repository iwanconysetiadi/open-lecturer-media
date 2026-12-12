#!/usr/bin/env node
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import * as instagram from './instagram.mjs';
import * as threads from './threads.mjs';
import { config, hasInstagramAuth, hasThreadsAuth, saveEnv } from './config.mjs';
import { checkPublicUrl, hasImage, resolveImageUrl } from './media.mjs';
import { platformsOf } from './platforms.mjs';
import { publishOne, runDue, validatePost } from './publisher.mjs';
import { STATUS, listPosts, readPost } from './queue.mjs';
import { formatTable, nowStamp, sleep, truncate } from './util.mjs';

const [command = 'help', ...rest] = process.argv.slice(2);

const hasFlag = (name) => rest.includes(`--${name}`);
const flagValue = (name, fallback = undefined) => {
  const i = rest.indexOf(`--${name}`);
  return i >= 0 && rest[i + 1] && !rest[i + 1].startsWith('--') ? rest[i + 1] : fallback;
};

const say = (msg = '') => console.log(msg);
const ok = (msg) => say(`[ok]  ${msg}`);
const warn = (msg) => say(`[!]   ${msg}`);
const bad = (msg) => say(`[x]   ${msg}`);

function expiryReport(label, iso) {
  if (!iso) {
    warn(`${label}: tanggal kedaluwarsa token tidak diketahui (isi *_TOKEN_EXPIRES_AT)`);
    return;
  }
  const ms = Date.parse(iso) - Date.now();
  const days = Math.floor(ms / 86_400_000);
  if (!Number.isFinite(ms)) warn(`${label}: tanggal token tidak bisa dibaca`);
  else if (days < 0) bad(`${label}: token kedaluwarsa ${Math.abs(days)} hari lalu`);
  else if (days < 7) warn(`${label}: token kedaluwarsa dalam ${days} hari — jalankan refresh --save`);
  else ok(`${label}: token berlaku ~${days} hari lagi`);
}

async function doctor() {
  say('Pemeriksaan kesiapan auto-post openlecturer');
  say('');

  Number(process.versions.node.split('.')[0]) >= 18
    ? ok(`Node.js ${process.versions.node}`)
    : bad(`Node.js ${process.versions.node} terlalu lama (butuh >= 18)`);

  existsSync(fileURLToPath(new URL('../.env', import.meta.url)))
    ? ok('.env ditemukan')
    : warn('.env belum ada — salin dari .env.example lalu isi');

  // --- Threads ---
  say('');
  say('Threads');
  if (!hasThreadsAuth()) {
    warn('belum dikonfigurasi (THREADS_USER_ID / THREADS_ACCESS_TOKEN kosong)');
  } else {
    ok(`user id ${config.userId}`);
    expiryReport('token', config.tokenExpiresAt);
    try {
      const me = await threads.whoAmI();
      ok(`terhubung sebagai @${me.username ?? '?'}`);
      if (me.id && String(me.id) !== config.userId) warn(`user id di .env beda dengan token (${me.id})`);
    } catch (err) {
      bad(`/me gagal: ${err.message}`);
    }
    try {
      const quota = await threads.publishingLimit();
      ok(`kuota publish ${quota.usage}/${quota.total} per 24 jam`);
    } catch (err) {
      bad(`cek kuota gagal: ${err.message}`);
    }
  }
  if (config.appId && config.appSecret) ok('app credential tersedia (refresh token bisa otomatis)');
  else warn('THREADS_APP_ID / THREADS_APP_SECRET kosong');

  // --- Instagram ---
  say('');
  say('Instagram');
  if (!hasInstagramAuth()) {
    warn(`belum dikonfigurasi (metode: ${instagram.method}) — INSTAGRAM_ACCESS_TOKEN kosong`);
  } else {
    ok(`metode ${instagram.method === 'unified' ? 'Unified login (System User token)' : 'Instagram login (60 hari)'}`);
    if (config.instagramUserId) ok(`user id ${config.instagramUserId}`);
    else if (instagram.method === 'unified') ok('user id dibaca otomatis dari token');
    if (instagram.method === 'unified') {
      ok('token System User (expiry diatur saat membuat konfigurasi)');
    } else {
      expiryReport('token', config.instagramTokenExpiresAt);
    }
    try {
      const me = await instagram.whoAmI();
      ok(`terhubung sebagai @${me.username ?? '?'}`);
      const type = me.account_type ?? me.accountType ?? '';
      if (type && !['BUSINESS', 'MEDIA_CREATOR', 'CREATOR'].includes(String(type).toUpperCase())) {
        warn('akun tampaknya bukan Business/Creator — publish Instagram akan ditolak');
      }
    } catch (err) {
      bad(`profil gagal dibaca: ${err.message}`);
    }
    try {
      const quota = await instagram.publishingLimit();
      ok(`kuota publish ${quota.usage}/${quota.total} per 24 jam`);
    } catch (err) {
      bad(`cek kuota gagal: ${err.message}`);
    }
    if (!config.instagramUserId) warn('INSTAGRAM_USER_ID kosong — id dibaca ulang dari token setiap kali');
  }

  // --- Media ---
  say('');
  say('Media');
  if (!config.mediaBaseUrl) {
    warn('MEDIA_BASE_URL kosong — post bergambar akan gagal');
  } else {
    ok(`base URL ${config.mediaBaseUrl}`);
    const sample = listPosts().find((p) => hasImage(p.meta?.image) && !/^https?:/i.test(p.meta.image));
    if (!sample) {
      warn('belum ada post bergambar untuk diuji');
    } else {
      const url = resolveImageUrl(sample.meta.image);
      const check = await checkPublicUrl(url);
      check.ok ? ok(`gambar contoh bisa diakses (${check.contentType})`) : bad(`gambar gagal diakses: ${check.detail} — ${url}`);
    }
  }

  // --- Antrean ---
  say('');
  say('Antrean');
  const posts = listPosts();
  const invalid = posts.filter((p) => p.error);
  invalid.length
    ? bad(`${invalid.length} file rusak: ${invalid.map((p) => p.fileName).join(', ')}`)
    : ok(`${posts.length} file terbaca`);

  say('');
  say('Perbaiki baris [x] dulu, lalu jalankan "npm run list".');
}

function list() {
  const posts = listPosts();
  if (!posts.length) {
    say('Folder queue/ kosong. Lihat queue/2026-12-16-0900-contoh-teks.md untuk formatnya.');
    return;
  }

  const rows = posts.map((p) => {
    const when = Date.parse(p.meta.when ?? '');
    const label = Number.isFinite(when) ? nowStamp(new Date(when)) : '??';
    const overdue = p.status === STATUS.QUEUED && Number.isFinite(when) && when < Date.now();
    const carousel = String(p.meta.images ?? '').split(',').map((s) => s.trim()).filter(Boolean);
    return [
      p.fileName,
      platformsOf(p.meta).join('+'),
      label,
      overdue ? `${p.status} (lewat)` : p.status,
      carousel.length ? `${carousel.length} gambar` : p.meta.image || '-',
      truncate(p.text, 40),
      p.error ?? '',
    ];
  });

  say(formatTable(rows, ['file', 'platform', 'jadwal', 'status', 'gambar', 'teks', 'catatan']));
}

async function whoami() {
  if (hasThreadsAuth()) {
    const me = await threads.whoAmI();
    say(`Threads    : @${me.username ?? '?'} (id ${me.id})`);
  } else {
    warn('Threads belum dikonfigurasi');
  }
  if (hasInstagramAuth()) {
    const me = await instagram.whoAmI();
    say(`Instagram  : @${me.username ?? '?'} (id ${me.id}, ${me.account_type ?? '?'})`);
  } else {
    warn('Instagram belum dikonfigurasi');
  }
}

async function limit() {
  if (hasThreadsAuth()) {
    const q = await threads.publishingLimit();
    say(`Threads   : ${q.usage}/${q.total} terpakai (sisa ${q.total - q.usage}) per 24 jam`);
  }
  if (hasInstagramAuth()) {
    const q = await instagram.publishingLimit();
    say(`Instagram : ${q.usage}/${q.total} terpakai (sisa ${q.total - q.usage}) per 24 jam`);
  }
  if (!hasThreadsAuth() && !hasInstagramAuth()) bad('Belum ada platform yang dikonfigurasi');
}

function login() {
  const url = threads.loginUrl();
  say('Buka URL ini di browser (login sebagai akun openlecturer):');
  say('');
  say(url);
  say('');
  say('Setelah menyetujui, Anda diarahkan ke Redirect URI dengan ?code=...');
  say('Lalu jalankan: node src/cli.mjs auth --code "KODE_ITU" --save');
}

async function auth() {
  if (!config.appId || !config.appSecret) {
    throw new Error('THREADS_APP_ID dan THREADS_APP_SECRET harus diisi di .env');
  }

  const code = flagValue('code');
  const shortToken = flagValue('token');
  if (!code && !shortToken) throw new Error('Pilih salah satu: --code <oauth-code> atau --token <short-lived-token>');

  let short = shortToken;
  if (code) {
    const res = await threads.exchangeCode(code);
    short = res.access_token;
    ok('Authorization code ditukar menjadi token');
  }

  let token = short;
  let expiresAt = '';
  try {
    const long = await threads.exchangeLongLived(short);
    token = long.access_token;
    expiresAt = new Date(Date.now() + Number(long.expires_in ?? 5_184_000) * 1000).toISOString();
    ok('Token ditukar menjadi long-lived (60 hari)');
  } catch (err) {
    warn(`Penukaran token gagal: ${err.message}`);
    warn('Mencoba token apa adanya — kemungkinan dari User Token Generator sudah long-lived.');
  }

  const me = await threads.whoAmI(token);

  say(`akun        : @${me.username ?? '?'} (id ${me.id})`);
  if (expiresAt) say(`berlaku s/d : ${nowStamp(new Date(expiresAt))}`);

  if (hasFlag('save')) {
    saveEnv({
      THREADS_ACCESS_TOKEN: token,
      THREADS_USER_ID: String(me.id),
      ...(expiresAt ? { THREADS_TOKEN_EXPIRES_AT: expiresAt } : {}),
    });
    ok('Disimpan ke .env');
  } else {
    warn('Belum disimpan. Tambahkan --save untuk menulis ke .env');
  }
}

async function refresh() {
  const only = String(flagValue('platform', '')).toLowerCase();

  if (only !== 'instagram' && config.token) {
    const res = await threads.refreshLongLived(config.token);
    const expiresAt = new Date(Date.now() + Number(res.expires_in ?? 5_184_000) * 1000).toISOString();
    ok(`Threads: token diperpanjang, berlaku s/d ${nowStamp(new Date(expiresAt))}`);
    if (hasFlag('save')) saveEnv({ THREADS_ACCESS_TOKEN: res.access_token, THREADS_TOKEN_EXPIRES_AT: expiresAt });
  }

  if (only !== 'threads' && config.instagramToken) {
    if (!instagram.canRefresh) {
      warn('Instagram: token Unified login tidak perlu diperpanjang (System User token)');
    } else {
      try {
        const res = await instagram.refreshToken(config.instagramToken);
        const expiresAt = new Date(Date.now() + Number(res.expires_in ?? 5_184_000) * 1000).toISOString();
        ok(`Instagram: token diperpanjang, berlaku s/d ${nowStamp(new Date(expiresAt))}`);
        if (hasFlag('save')) saveEnv({ INSTAGRAM_ACCESS_TOKEN: res.access_token, INSTAGRAM_TOKEN_EXPIRES_AT: expiresAt });
      } catch (err) {
        bad(`Instagram: ${err.message}`);
      }
    }
  }

  if (hasFlag('save')) ok('Perubahan ditulis ke .env');
  else warn('Belum disimpan. Tambahkan --save untuk menulis ke .env');
}

function check(files) {
  const targets = files.length ? files.map((f) => readPost(f)) : listPosts();
  if (!targets.length) {
    say('Tidak ada file untuk diperiksa.');
    return;
  }

  let problems = 0;
  for (const post of targets) {
    const report = validatePost(post);
    if (report.problems.length) {
      problems += 1;
      bad(`${post.fileName} [${report.platforms.join('+')}]`);
      for (const p of report.problems) say(`        - ${p}`);
    } else {
      ok(`${post.fileName} [${report.platforms.join('+')}] — ${post.text.length} karakter${report.imageUrl ? ' + gambar' : ''}`);
    }
    for (const w of report.warnings) warn(`${post.fileName}: ${w}`);
  }

  say('');
  say(problems ? `${problems} file perlu diperbaiki.` : 'Semua file valid.');
  if (problems) process.exitCode = 1;
}

async function postNow(file) {
  if (!file) throw new Error('Sebutkan file: node src/cli.mjs post queue/namafile.md');
  const post = readPost(file);
  const dryRun = config.dryRun || hasFlag('dry-run');

  say(`Publish ${post.fileName}`);
  const result = await publishOne(post, { dryRun, log: (m) => say(m) });
  ok(dryRun ? 'Uji coba selesai — tidak ada yang dikirim ke API' : 'Selesai');
  if (!dryRun) say(JSON.stringify(result.results, null, 2));
}

async function run() {
  const dryRun = config.dryRun || hasFlag('dry-run');
  say(`Cek antrean — ${nowStamp()}${dryRun ? ' (mode uji coba)' : ''}`);

  const summary = await runDue({ dryRun, log: say });

  say('');
  say(
    dryRun
      ? `Rencana: ${summary.planned} siap, ${summary.skipped} dilewati, ${summary.failed} bermasalah`
      : `Hasil: ${summary.published} tayang, ${summary.failed} gagal, ${summary.skipped} dilewati`,
  );

  if (summary.failed > 0) process.exitCode = 1;
}

async function watch() {
  const interval = Number(flagValue('interval', 300));
  say(`Mode pantau: cek antrean setiap ${interval} detik. Hentikan dengan Ctrl+C.`);

  let running = false;
  const tick = async () => {
    if (running) return;
    running = true;
    try {
      await run();
    } catch (err) {
      bad(err.message);
    } finally {
      running = false;
      say(`--- menunggu ${interval} detik ---`);
    }
  };

  await tick();
  for (;;) {
    await sleep(interval * 1000);
    await tick();
  }
}

function help() {
  say(`openlecturer auto-post — Threads + Instagram (gratis, tanpa dependency)

Pemakaian:
  node src/cli.mjs <perintah> [opsi]

Perintah:
  doctor              Cek .env, token, kuota, dan URL gambar
  list                Tampilkan antrean dari folder queue/
  check [file...]     Validasi isi post tanpa memanggil API
  post <file>         Publish satu file sekarang (abaikan jadwal)
  run                 Publish semua post yang sudah jatuh tempo
  watch               Jalankan "run" berulang (--interval 300)
  login               Cetak URL OAuth Threads
  auth --code <kode>  Tukar code Threads menjadi long-lived token (--save)
  auth --token <t>    Tukar short-lived token (--save)
  refresh             Perpanjang token Threads & Instagram (--save)
  whoami              Akun yang terhubung
  limit               Sisa kuota publish 24 jam
  help                Pesan ini

Opsi umum:
  --dry-run             Simulasi, tanpa memanggil API publish
  --save                Simpan token hasil auth/refresh ke .env
  --platform <nama>     Batasi refresh ke threads atau instagram`);
}

const commands = {
  doctor,
  list,
  check: () => check(rest.filter((a) => !a.startsWith('--'))),
  post: () => postNow(rest.find((a) => !a.startsWith('--'))),
  run,
  watch,
  login,
  auth,
  refresh,
  whoami,
  limit,
  help,
};

try {
  const handler = commands[command];
  if (!handler) {
    bad(`Perintah tidak dikenal: ${command}`);
    help();
    process.exitCode = 1;
  } else {
    await handler();
  }
} catch (err) {
  bad(err.message);
  if (process.env.DEBUG === '1' && err.stack) say(err.stack);
  process.exitCode = 1;
}
