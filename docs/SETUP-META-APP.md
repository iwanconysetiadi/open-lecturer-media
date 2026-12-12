# Setup Meta app (gratis)

Satu app bisa menangani Threads dan Instagram. App **tidak perlu App Review** selama hanya dipakai untuk akun Anda sendiri yang terdaftar sebagai tester. App Review baru diperlukan kalau orang lain memakai app ini.

Waktu: sekitar 20 menit.

---

## Bagian 1 — Threads

### 1. Buat app

1. Buka <https://developers.facebook.com/apps> → **Create app**
2. Use case: pilih yang menyebut **Threads** (kalau tidak ada, pilih *Other* lalu tambahkan produk Threads API)
3. Nama app bebas, mis. `openlecturer-autopost`

### 2. Ambil kredensial

**App settings → Basic**:

- `App ID` → isi `THREADS_APP_ID`
- `App secret` → isi `THREADS_APP_SECRET` (klik *Show*)

### 3. Daftarkan Redirect URI

**Threads API → Settings** → *Redirect callbacks*:

```
https://localhost:8721/callback
```

Harus `https`, bukan `http`. Nilai ini harus **sama persis** dengan `THREADS_REDIRECT_URI` di `.env`.

### 4. Daftarkan akun sebagai tester

**App roles → Roles → Add people → Threads Tester**, masukkan username Threads Anda.

Lalu buka akun tersebut di aplikasi/browser Threads:

> Settings → Account → **Website permissions** → *Invites* → Accept

Tanpa langkah ini, token akan ditolak dengan pesan seperti *"User has not authorized application"*.

### 5. Ambil token

**Cara cepat (disarankan):** menu **Use cases** → **Access Threads API** → **Customize** → tab **Settings**. Scroll ke bawah ke **User Token Generator**, klik **Generate Access Token** di baris akun Anda, setujui layar izin, salin tokennya.

Sebelum itu, pastikan di **Permissions and features** kedua izin ini aktif (status *Ready for testing*):

- `threads_basic` — biasanya sudah aktif
- `threads_content_publish` — **tidak aktif default**, klik **+ Add**

Tanpa `threads_content_publish`, token tetap terbit tapi akan gagal saat publish.

```powershell
node src/cli.mjs auth --token "TOKEN_DARI_DASHBOARD" --save
```

Perintah itu menukar token menjadi 60 hari (kalau perlu) dan mengisi `THREADS_USER_ID` otomatis.

**Cara OAuth:**

```powershell
npm run login          # buka URL yang tercetak, setujui akses
node src/cli.mjs auth --code "KODE_DARI_URL" --save
```

### 6. Verifikasi

```powershell
npm run doctor
```

Harus muncul `[ok] terhubung sebagai @openlecturer` dan kuota publish.

---

## Bagian 2 — Instagram

Syarat: akun Instagram harus **Business** atau **Creator**. Ubah di aplikasi IG: *Settings → Account type and tools → Switch to professional account*.

### 1. Tambahkan produk Instagram

Di app yang sama: **Add product → Instagram → API setup with Instagram login**.

### 2. Daftarkan tester

**Instagram → API setup with Instagram login → Add account** (atau *Roles → Instagram Testers*), masukkan username IG Anda.

Terima undangan di aplikasi IG: *Settings → Apps and websites → Tester invites → Accept*.

### 3. Ambil token

Di halaman yang sama, klik **Generate token** untuk akun tersebut, dengan scope:

- `instagram_business_basic`
- `instagram_business_content_publish`

Salin dua nilai:

- **Instagram business account ID** → `INSTAGRAM_USER_ID`
- **Access token** → `INSTAGRAM_ACCESS_TOKEN`

Token dari dashboard berlaku singkat. Segera perpanjang:

```powershell
node src/cli.mjs refresh --platform instagram --save
```

### 4. Verifikasi

```powershell
npm run doctor
```

Harus muncul `[ok] terhubung sebagai @akun (BUSINESS)`.

Kalau muncul peringatan *bukan Business/Creator*, publish akan ditolak — ubah tipe akun dulu.

---

## Bagian 3 — Hosting gambar gratis

Meta tidak menerima upload file; ia mengambil gambar dari **URL publik**. Opsi gratis:

### A. GitHub + jsDelivr (disarankan)

1. Buat repo **publik** (mis. `openlecturer-media`)
2. Commit folder `media/`
3. Isi `.env`:

```
MEDIA_BASE_URL=https://cdn.jsdelivr.net/gh/USERNAME/openlecturer-media@main/
```

Catatan: file baru butuh 1–2 menit muncul di jsDelivr (ada cache). Untuk file yang belum ter-cache, `raw.githubusercontent.com` bisa jadi alternatif sementara.

### B. Cloudflare R2

Free tier 10 GB, tanpa biaya egress. Buat bucket → aktifkan akses publik → `MEDIA_BASE_URL` = URL publik bucket.

### C. Imgur / lain-lain

Bisa, asalkan URL langsung menuju file gambar (bukan halaman HTML) dan tidak butuh login.

### Uji

```powershell
npm run doctor
```

Cari baris `[ok] gambar contoh bisa diakses (image/jpeg)`.

---

## Perawatan token

| Token | Masa berlaku | Perpanjang |
|---|---|---|
| Threads long-lived | 60 hari | `node src/cli.mjs refresh --save` |
| Instagram long-lived | 60 hari | `node src/cli.mjs refresh --platform instagram --save` |

Perpanjangan hanya berhasil kalau token **belum** kedaluwarsa dan sudah berumur minimal 24 jam. Jadwalkan pengingat tiap 45 hari — kalau lewat, harus login ulang dari awal.

`npm run doctor` menampilkan sisa hari token, jadi cukup jalankan sesekali.
