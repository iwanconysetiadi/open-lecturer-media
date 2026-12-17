---
when: 2026-12-17T16:00+07:00
platform: threads
status: posted
thread: yes
topic: AI
images: media/file-thread-01.jpg, media/file-thread-02.jpg, media/file-thread-03.jpg, media/file-thread-04.jpg, media/file-thread-05.jpg, media/file-thread-06.jpg, media/file-thread-07.jpg, media/file-thread-08.jpg, media/file-thread-09.jpg, media/file-thread-10.jpg, media/file-thread-11.jpg, media/file-thread-12.jpg, media/file-thread-13.jpg, media/file-thread-14.jpg, media/file-thread-15.jpg
alt: Panduan manajemen berkas Open Lecturer: folder proyek, artefak, template, ekspor, dan backup
posted_at: 2026-12-17T15:40:33.676Z
threads_post_id: 18118237166607916
threads_permalink: https://www.threads.com/@openlecturer/post/DhDg44dGXfp
threads_parts: 15
---

01/15 · Di mana berkas saya sebenarnya?

Berkas proyek tidak terkunci di dalam aplikasi. Saat proyek dibuat, Anda menautkan percakapan ke folder workspace di komputer. Folder itulah rumah berkas Anda.

Aplikasi mengingat lokasinya, bukan menyalin isinya. Untuk pertanyaan singkat yang tidak menghasilkan berkas, percakapan mandiri sudah cukup.
+++
02/15 · Proyek = folder pilihan Anda

Proyek lahir saat percakapan ditautkan ke sebuah folder workspace. Folder itu menjadi root proyek.

Berkas tetap berada di folder yang Anda pilih, di komputer Anda sendiri. Open Lecturer tidak memindahkannya ke tempat lain. Aplikasi hanya mengingat path root itu.
+++
03/15 · Satu proyek, beberapa root

Proyek bisa punya lebih dari satu root. Contoh: naskah ada di folder manuskrip, pustaka dan gambar pendukung ada di folder referensi.

Setiap root bisa dibaca dari percakapan proyek. Anda tidak perlu menggabungkan semua folder menjadi satu hanya agar asisten bisa membacanya.
+++
04/15 · Apa saja yang tersimpan bersama proyek

Percakapan, dokumen Writing, sumber LaTeX, sumber presentasi, dataset, figure, notebook, dan artefak studio terkumpul di proyek.

Karena proyek mengingat root-nya, berkas yang sama tersedia di setiap percakapan yang terkait. Anda tidak perlu melampirkan ulang berkas yang sama.
+++
05/15 · Melihat berkas tanpa membuka satu per satu

Buka Projects → pilih proyek → tab Artifacts. Di situ tercantum semua berkas di bawah root proyek, lengkap dengan pencarian.

Tab Overview menampilkan artefak terbaru, jumlah manuskrip, slide, temuan, percakapan, dan informasi root. Gunakan Artifacts saat ingin cepat menemukan berkas.
+++
06/15 · Saat asisten bekerja dengan berkas

Di percakapan, tab Work menampilkan berkas yang dihasilkan, pratinjau, dokumen, deck, notebook, dan diagram.

Tab Review menampilkan berkas yang berubah beserta diff, sehingga Anda bisa memeriksa perubahan asisten sebelum diterima.

File explorer mengelola berkas proyek dan perubahan git; terminal menampilkan perintah yang berjalan.
+++
07/15 · Template: didaftarkan, bukan disalin

Di Settings → Templates, Add template mencatat nama, kategori, folder template, dan main file atau style file. Berkasnya tetap di lokasi aslinya; aplikasi hanya mengingat path-nya.

Remove registration berhenti memakai template tanpa menghapus berkasnya. LaTeX Studio tidak menerapkan template sekali klik: salin berkas template ke proyek atau mulai dari proyek yang sudah memakainya.
+++
08/15 · Referensi tetap di pustaka Zotero

Anda tidak perlu menyalin seluruh perpustakaan ke dalam proyek. Tab References membaca pustaka Zotero Anda.

Cari referensi, lalu pilih Insert citation untuk menambahkan kuncinya ke draf sebagai [@key]. Kunci yang sama dipakai saat ekspor ke LaTeX.

Perpustakaan tetap terkelola di Zotero; proyek menyimpan sitasi dan naskahnya.
+++
09/15 · Ke mana hasil ekspor pergi?

- Writing: Download mengekspor Markdown; Copy LaTeX menyalin versi LaTeX.
- Presentasi: PDF diunduh dari Preview di Presentation Studio.
- Scientific Data: figure diekspor sebagai SVG; Report disalin sebagai Markdown; notebook dan analisis bisa diekspor ke Jupyter, Google Colab, atau Kaggle.
+++
10/15 · Hasil compute kembali ke proyek

Di Scientific Data Studio, dataset, variabel, dan pengaturan analisis tersimpan per proyek. Saat proyek dibuka lagi, pekerjaan bisa dilanjutkan.

Compute mengekspor analisis atau notebook Python ke runtime luar. Import results membawa keluaran kembali ke proyek beserta provenance — catatan asal hasilnya.
+++
11/15 · Arsip, hapus, lepas root

Melepas root hanya mencabut akses proyek ke folder itu; berkas di disk tidak terhapus.

Mengarsipkan proyek tidak menghapus berkas workspace di disk. Menghapus item arsip hanya menghapus catatan percakapan atau tim di aplikasi; berkas proyek tetap ada di folder Anda.
+++
12/15 · Backup tetap di tangan Anda

Karena berkas tinggal di folder pilihan Anda, cadangan utamanya juga di sana.

Cadangkan folder proyek dan pustaka Zotero seperti berkas kerja lainnya. Jangan mengandalkan aplikasi sebagai satu-satunya cadangan berkas Anda.
+++
13/15 · Kebiasaan rapi

- Pisahkan proyek per pekerjaan: satu manuskrip, satu pengajaran, atau satu analisis data.
- Simpan figure, tabel, dan berkas .bib di dalam folder proyek agar mudah ditemukan.
- Biarkan folder template terdaftar di lokasinya.
- Di LaTeX Studio, pilih Compile root ke berkas utama.
+++
14/15 · Cek cepat saat berkas bermasalah

- Berkas tidak terlihat asisten? Pastikan berkas ada di folder proyek yang dipilih.
- Artefak sulit dicari? Buka Projects → Artifacts.
- Template gagal dipakai? Periksa folder terdaftar dan entrypoint-nya.
- Data tidak muncul? Pastikan Anda membuka proyek yang benar.
+++
15/15 · Intinya

Open Lecturer mengatur akses, percakapan, dan artefak. Folder Anda tetap menjadi pemilik berkasnya.

Pilih folder proyek dengan sadar, biarkan aplikasi mengingat lokasinya, lalu cadangkan sendiri berkas penting Anda.

openlecturer.site
