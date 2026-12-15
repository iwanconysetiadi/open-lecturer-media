---
when: 2026-12-16T14:00+07:00
platform: threads
status: posted
thread: yes
topic: AI
images: media/provider-thread-01.jpg, media/provider-thread-02.jpg, media/provider-thread-03.jpg, media/provider-thread-04.jpg, media/provider-thread-05.jpg, media/provider-thread-06.jpg, media/provider-thread-07.jpg, media/provider-thread-08.jpg, media/provider-thread-09.jpg, media/provider-thread-10.jpg, media/provider-thread-11.jpg, media/provider-thread-12.jpg, media/provider-thread-13.jpg, media/provider-thread-14.jpg, media/provider-thread-15.jpg, media/provider-thread-16.jpg, media/provider-thread-17.jpg, media/provider-thread-18.jpg
alt: Panduan provider Open Lecturer: dua cara menyambungkan AI lewat kunci API atau program CLI
posted_at: 2026-12-15T23:38:46.456Z
threads_post_id: 18121676117039744
threads_permalink: https://www.threads.com/@openlecturer/post/Dg_N9DeEsu0
threads_parts: 18
---

01/18 · Dua cara memakai AI di Open Lecturer

Supaya asisten bisa menjawab, Open Lecturer butuh "otak" AI. Ada dua cara menyambungkannya:

1. Pakai kunci API — cukup tempel kunci dari layanan AI di pengaturan aplikasi.
2. Pakai program CLI — pasang aplikasi tambahan, lalu login dengan akun atau langganan yang sudah Anda punya.

Keduanya sama-sama resmi. Pilih yang paling sesuai dengan akun Anda.
+++
02/18 · Empat istilah, satu gambar

Bayangkan Open Lecturer seperti ruang kerja:

- Asisten (Nora, Kira, ...) = staf dengan tugas tertentu.
- Engine = siapa yang menjalankan tugas, bisa staf bawaan aplikasi atau program tambahan.
- Provider = layanan yang memberi akses ke AI (mis. OpenAI, Anthropic, Google).
- Model = AI-nya sendiri (mis. GPT, Claude, Gemini).

Anda cukup mengatur dua hal terakhir lewat salah satu cara tadi.
+++
03/18 · Cara 1: kunci API (tanpa pasang apa-apa)

Anda tidak perlu memasang program tambahan. Buka Settings → Model, tambahkan layanan AI, tempel kunci API, lalu pilih model.

Semua asisten bawaan (20 di antaranya) sudah siap memakai cara ini.

Cocok kalau Anda:
- belum punya langganan AI tertentu,
- suka bayar sesuai pemakaian,
- atau memakai layanan perantara/gateway kampus.
+++
04/18 · Cara 2: program CLI (pakai akun/langganan)

CLI adalah program tambahan yang dijalankan dengan mengetik perintah di terminal. Di Open Lecturer, CLI yang didukung antara lain OpenCode, Antigravity, Claude Code, Codex CLI, dan Gemini CLI.

Anda login di program itu dengan akun atau langganan yang sudah ada. Setelah tersambung, model dari akun itu bisa dipakai di Open Lecturer.

Cocok kalau Anda sudah berlangganan ChatGPT, Claude, Google, atau OpenCode.
+++
05/18 · Jangan tertukar

Dua cara ini diatur di tempat berbeda dan tidak saling mengisi otomatis:

- Kunci API diatur di Settings → Model.
- Akun CLI diatur di program CLI masing-masing.

Kalau model tidak muncul di daftar, tanyakan dulu: "Saya menambahkannya di tempat yang mana?" Menambah kunci di Settings → Model tidak akan mengubah isi akun di OpenCode, dan sebaliknya.
+++
06/18 · Cara 1 — langkah 1: tambah layanan

Buka Settings → Model, lalu pilih Add Model → Add manually.

Pilih nama layanan: OpenAI, Anthropic (Claude), Gemini, OpenCode Go, OpenRouter, DeepSeek, dan lainnya. Untuk layanan yang tidak ada di daftar, pilih Custom (layanan lain yang kompatibel).

Alamat layanan (base URL) biasanya sudah terisi otomatis. Biarkan seperti itu. Tombol reset mengembalikannya bila tidak sengaja berubah.
+++
07/18 · Cara 1 — langkah 2: tempel kunci dan pilih model

Tempel kunci API, yaitu kode rahasia dari halaman akun layanan AI Anda. Perlakukan seperti kata sandi.

Untuk cadangan, Anda bisa menulis beberapa kunci (satu per baris atau dipisah koma).

Lalu klik ikon pencarian untuk mengambil daftar model, atau ketik nama model langsung dari panduan layanan. Simpan.
+++
08/18 · Cara 1 — langkah 3: nyalakan dan uji

Aktifkan modelnya: switch provider menyalakan semua model; buka provider bila hanya ingin menyalakan sebagian.

Klik health check untuk memastikan kunci dan alamat benar. Titik menunjukkan hasil dan kecepatannya.

Buka Assistants, pilih/duplikat asisten, lalu atur Default Configuration → Model.

Model baru bisa dipakai kalau sudah aktif dan sudah dipilih di asisten.
+++
09/18 · Cara 1 — kalau ada masalah

- Kuota habis? Aplikasi menawarkan model cadangan; pekerjaan tidak hilang.
- Muncul error 404 atau jawaban aneh? Periksa alamat layanan dan jenis API-nya.
- Health check gagal? Cek kunci, alamat, dan nama model.

Jangan membagikan kunci API ke percakapan, tangkapan layar, atau bahan ajar. Simpan di perangkat sendiri dan hapus layanan yang sudah tidak dipakai.
+++
10/18 · Cara 2 — langkah 1: pasang programnya

Unduh program CLI dari situs resminya, pasang, lalu buka terminal baru.

Ketik nama programnya diikuti --version, misalnya:
opencode --version

Kalau muncul nomor versi, program sudah dikenali komputer.

Buka program itu di terminal, lalu selesaikan login (akun/langganan atau kunci API) sesuai petunjuk yang muncul. Setelah itu tutup dan buka ulang Open Lecturer.
+++
11/18 · Cara 2 — langkah 2: periksa di Settings → Agents

Buka Settings → Agents, cari kartu program Anda, lalu klik Test Connection.

Arti statusnya:
- Online: tersambung, tetapi belum tentu sudah login.
- Needs Sign-in: harus login dulu lewat programnya.
- Offline: program ada tapi gagal tersambung — cek login, internet, atau proxy.
- Missing: program tidak ditemukan — pasang atau tunjukkan lokasinya lewat Configure.
- Unchecked: belum diuji.
+++
12/18 · Cara 2 — langkah 3: pilih di asisten

Buka Assistants. Asisten resmi tidak bisa diedit langsung, jadi duplikasi dulu, misalnya beri nama "Kira — Latihan".

Di editor asisten, pilih Engine sesuai program CLI Anda. Daftar model akan mengikuti program itu.

Atur modelnya di Default Configuration, simpan, dan pastikan asisten aktif di tab Enabled.

Mulai percakapan baru. Percakapan lama tetap memakai pengaturan lamanya.
+++
13/18 · OpenCode

Pasang program opencode, lalu jalankan di terminal:
opencode

Setelah jendelanya terbuka, ketik di dalam OpenCode (bukan di PowerShell):
/connect — untuk menyambungkan akun, misalnya OpenCode Go
/models — untuk memilih model

Kirim satu pesan uji. Tutup, lalu di Open Lecturer pilih Engine OpenCode dan model yang tadi muncul.
+++
14/18 · OpenCode Go

OpenCode gratis. OpenCode Go adalah layanan berlangganan opsional dengan batas pemakaian.

Akun Go bisa dipakai lewat dua jalan:
- Lewat program: /connect di OpenCode.
- Lewat kunci API: Settings → Model → preset OpenCode Go; alamatnya sudah tersedia, Anda tinggal menempel kunci.

Pilih salah satu. Akun di program dan kunci di pengaturan aplikasi tidak saling tersambung.
+++
15/18 · Antigravity

Program CLI-nya bernama agy (dari Google). Pasang, lalu login dengan akun Google Anda di dalam agy.

Daftar modelnya dibaca dari perintah agy models.

Di Open Lecturer: Settings → Agents → Test Connection, lalu pilih Engine Antigravity di asisten dan pilih model yang muncul.

Ada mode Default, Accept Edits, Plan, dan Full Auto. Full Auto menjalankan perintah tanpa bertanya — pakai dengan sadar.
+++
16/18 · Claude Code

Pasang program claude, lalu login dengan akun Claude Anda di terminal. Bisa juga memakai kunci API Anthropic lewat pengaturan tambahan di Configure.

Setelah itu: Settings → Agents → Test Connection, lalu di asisten pilih Engine Claude Code dan pilih model dari daftarnya.

Skill bawaan Claude Code tetap terbaca, dan engine ini bisa dipakai untuk kerja tim.
+++
17/18 · GPT lewat Codex CLI

Pasang program codex, lalu login dengan akun ChatGPT atau kunci API OpenAI.

Ketersediaan model GPT mengikuti paket akun Anda, jadi daftarnya bisa berbeda antar pengguna.

Settings → Agents → Test Connection. Di asisten, pilih Engine Codex CLI, lalu pilih model GPT yang muncul.

Gemini CLI (perintah gemini) bekerja dengan pola yang sama: pasang, login, uji koneksi, pilih engine dan model.
+++
18/18 · Ringkasan dan cek cepat

Cara 1 (kunci API): Settings → Model → tambah layanan → tempel kunci → pilih model → pilih di asisten.
Cara 2 (CLI): pasang program → login → Settings → Agents → pilih Engine dan model di asisten.

Masalah tersering:
- Tombol kirim mati → belum ada model aktif.
- Model tak muncul → salah tempat menambahkannya.
- Error 404 → alamat/jenis API keliru.
- Health check gagal → kunci, alamat, atau nama model.

Uji dulu dengan satu percakapan kecil.

openlecturer.site
