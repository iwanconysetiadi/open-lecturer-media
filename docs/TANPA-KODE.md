# Opsi tanpa koding (gratis)

Kalau kebutuhan Anda hanya "posting rutin 1–3 kali sehari di Threads", Anda sebenarnya tidak perlu repo ini. Dua fitur bawaan berikut gratis dan lebih tahan terhadap perubahan API.

## 1. Penjadwalan bawaan Threads

Sejak Januari 2025, Threads punya penjadwalan resmi untuk **semua akun** (bukan hanya bisnis).

1. Tulis post di composer Threads
2. Klik menu **⋯** di pojok composer
3. Pilih **Schedule**
4. Tentukan tanggal & jam → **Schedule**

Batasannya:

| Aturan | Nilai |
|---|---|
| Jarak maksimal ke depan | 75 hari |
| Lokasi post terjadwal | folder **Drafts** |
| Bisa dibatalkan/diubah | ya, sebelum waktunya |
| Balasan komentar | tidak bisa dijadwalkan |

## 2. Meta Business Suite (Instagram + Threads + Facebook)

<https://business.facebook.com/latest/composer>

- Bisa menyusun beberapa post sekaligus dalam satu kalender
- Mendukung Instagram, Facebook, dan (di banyak akun) Threads
- Gratis, tanpa app developer

Cocok kalau Anda ingin melihat semua jadwal dalam satu tampilan.

## Kapan sebaiknya pakai repo ini?

| Situasi | Rekomendasi |
|---|---|
| Posting manual beberapa kali seminggu | Penjadwalan bawaan |
| Konten berasal dari data/otomatis (mis. daftar kredit kuliah, hasil rekap) | **repo ini** |
| Satu file ingin tayang di Threads **dan** Instagram bersamaan | **repo ini** |
| Butuh jejak audit (post mana tayang kapan, link-nya apa) | **repo ini** |
| Tidak mau PC/server menyala | Penjadwalan bawaan |

Perbedaan penting: penjadwalan bawaan disimpan di server Meta dan tetap jalan walau HP mati. Repo ini menjalankan cron di mesin Anda, jadi butuh PC menyala atau hosting.

## Saran praktis

Mulai dengan penjadwalan bawaan selama 2 minggu. Kalau ternyata repot karena harus menyalin konten satu per satu, atau karena kontennya dihasilkan dari proses lain, baru pindah ke repo ini. Membangun otomasi untuk alur yang belum stabil biasanya berakhir dengan skrip yang tidak pernah dipakai.
