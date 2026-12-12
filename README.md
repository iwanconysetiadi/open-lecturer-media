# openlecturer auto-post

Posting terjadwal ke **Threads + Instagram** dari file markdown. Gratis, tanpa dependency npm, tanpa server.

Cara kerjanya sederhana: satu file `.md` di folder `queue/` = satu post. Script memeriksa jadwal, memanggil API resmi Meta, lalu menulis balik link postingan ke file tersebut. Semua jejak ada di file, bukan di database.

## Status

| Bagian | Status |
|---|---|
| Publisher Threads (teks + gambar) | siap |
| Publisher Instagram (gambar wajib, JPEG) | siap |
| Antrean berbasis file + riwayat hasil | siap |
| Penjadwal Windows (Task Scheduler) | siap |
| Auto-reply komentar | belum (lihat bagian Batasan) |
| DM / balas post orang lain | **tidak akan dibuat** — melanggar aturan Meta |

## Prasyarat

1. **Node.js 18+** (di mesin ini sudah v24)
2. **Akun Threads** dan/atau **Instagram Business/Creator**
3. **Meta app** — gratis, lihat [`docs/SETUP-META-APP.md`](docs/SETUP-META-APP.md)
4. **Hosting gambar publik** — paling murah: repo GitHub publik + jsDelivr (gratis)

## Mulai cepat

```powershell
Copy-Item .env.example .env
# isi .env (lihat docs/SETUP-META-APP.md)
npm run doctor          # cek token, kuota, URL gambar
npm run list            # lihat antrean
node src/cli.mjs check  # validasi semua post tanpa memanggil API
node src/cli.mjs run --dry-run
npm run run             # publish yang sudah jatuh tempo
```

Contoh nyata: dua file di `queue/` sudah tersedia dalam status `draft`, jadi tidak akan ikut terkirim sampai Anda ubah `status` menjadi `queued`.

## Format file antrean

`queue/2026-12-20-0900-judul.md`

```markdown
---
when: 2026-12-20T09:00+07:00
platform: threads
status: queued
image: media/poster.jpg
alt: Poster openlecturer batch Desember
---
Teks post di sini. Baris kosong dipisah baris kosong, seperti biasa.
```

| Field | Wajib | Isi |
|---|---|---|
| `when` | ya | Waktu tayang, format ISO dengan zona waktu (`+07:00`) |
| `platform` | tidak | `threads` (default), `instagram`, atau `both` |
| `status` | tidak | `draft`, `queued` (default), `posted`, `failed`, `skipped` |
| `image` | IG: ya | Path lokal (`media/x.jpg`) atau URL `https://...`. Kosongkan untuk teks saja |
| `alt` | tidak | Teks alternatif gambar, maks 1000 karakter |

Field hasil ditulis otomatis setelah publish: `posted_at`, `threads_post_id`, `threads_permalink`, `ig_post_id`, `ig_permalink`, atau `error`.

**Aturan status:** hanya `queued` yang diproses oleh `run`. `draft` = aman untuk disimpan, `posted` = jangan diedit ulang, `failed` = perbaiki lalu ubah kembali ke `queued`.

## Perintah

| Perintah | Fungsi |
|---|---|
| `npm run doctor` | Diagnosa lengkap: token, kuota, akun, URL gambar |
| `npm run list` | Tabel antrean |
| `node src/cli.mjs check [file]` | Validasi teks/gambar/limit per platform |
| `node src/cli.mjs post <file>` | Publish satu file sekarang, abaikan jadwal |
| `npm run run` | Publish semua yang jatuh tempo |
| `node src/cli.mjs watch` | Loop tiap 5 menit (`--interval 60`) |
| `npm run limit` | Sisa kuota Threads & Instagram |
| `node src/cli.mjs whoami` | Akun yang terhubung |
| `node src/cli.mjs refresh --save` | Perpanjang token 60 hari |
| `node src/cli.mjs auth --code ... --save` | Login Threads via OAuth |

Tambahkan `--dry-run` di mana saja untuk simulasi tanpa memanggil API publish.

> Catatan: pakai `node src/cli.mjs run --dry-run`, **bukan** `npm run run -- --dry-run`. npm punya flag `--dry-run` sendiri dan menelannya sebelum sampai ke script.

## Penjadwalan otomatis (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File scripts\daftarkan-jadwal.ps1 -IntervalMinutes 5
```

Script itu mendaftarkan tugas bernama `openlecturer-autopost` yang menjalankan `run` setiap 5 menit dan menulis log ke `.logs\run.log`. Hapus dengan `scripts\hapus-jadwal.ps1`.

Catatan jujur: penjadwal ini jalan hanya saat PC menyala dan Anda login. Kalau butuh benar-benar 24/7 tanpa PC, pakai VPS gratis tier atau GitHub Actions (cron minimum 5 menit, bisa delay saat ramai).

## Batasan platform (dari dokumentasi Meta)

| | Threads | Instagram |
|---|---|---|
| Panjang teks | 500 karakter | 2.200 karakter |
| Gambar | JPG/PNG, maks 8 MB | **JPEG saja**, rasio 4:5–1.91:1 |
| Post teks saja | bisa | **tidak bisa**, wajib gambar |
| Kuota | 250 post / 24 jam | kuota lebih ketat, cek `npm run limit` |
| Link | maks 5 per post | tidak dibatasi ketat |
| Penjadwalan API | tidak ada, harus cron sendiri | tidak ada, harus cron sendiri |
| Container kedaluwarsa | 24 jam | 24 jam |

## Yang tidak bisa dilakukan (dan alasannya)

- **DM promosi massal** — Threads tidak punya DM API sama sekali. Instagram hanya mengizinkan balasan dalam 24 jam setelah orang mengirim pesan lebih dulu.
- **Balas post orang lain untuk promosi** — secara teknis ada keyword search, tapi ini spam dan melanggar Meta Platform Terms. Risikonya: token app dicabut, akun dibatasi.
- **Auto-follow / auto-like** — tidak ada endpoint-nya.
- **Edit post setelah tayang** — tidak ada API edit.

Yang aman dan tetap otomatis: membalas komentar **di post sendiri** (Threads: `threads_read_replies` + `threads_manage_replies`, Instagram: `instagram_business_manage_comments`). Belum dibangun di repo ini.

## Struktur

```
src/
  cli.mjs         perintah command line
  publisher.mjs   validasi + alur publish 2 langkah
  platforms.mjs   pemetaan nama platform -> adapter
  threads.mjs     adapter Threads Graph API
  instagram.mjs   adapter Instagram Graph API
  http.mjs        pemanggil Graph API + retry + error Meta
  queue.mjs       parser frontmatter & status
  media.mjs       resolusi URL gambar + validasi file
  config.mjs      .env loader & penyimpanan token
queue/            satu file = satu post
media/            gambar (di-commit ke repo publik agar dapat URL)
scripts/          generator gambar contoh, penjadwal Windows
docs/             panduan setup & opsi tanpa koding
```

## Troubleshooting

| Gejala | Penyebab umum |
|---|---|
| `Container ERROR` (Threads) | URL gambar tidak bisa diakses publik, atau bukan JPG/PNG |
| `Container Instagram ERROR` | Gambar PNG, rasio aneh, atau URL pakai redirect |
| `kuota publish habis` | Tunggu 24 jam bergulir, atau pecah jadwal |
| `Invalid OAuth access token` | Token kedaluwarsa → `refresh --save` atau `auth` ulang |
| `Instagram tidak menerima post teks saja` | Tambahkan `image` |
| `Gambar contoh gagal diakses` | `MEDIA_BASE_URL` salah, atau file belum di-push ke repo |

Set `DEBUG=1` untuk melihat stack trace: `$env:DEBUG=1; npm run run`.
