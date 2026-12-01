# Video Presentasi NusaPeta

## Format produksi

**Durasi target:** 8 menit. **Format:** 16:9, 1920×1080, MP4 H.264, 30 fps; suara narasi jelas, subtitle bahasa Indonesia disarankan. Ini adalah rundown dan panduan rekaman, bukan file video yang telah dibuat.

**Gaya:** rekaman layar aplikasi diselingi diagram arsitektur dan potongan kode pendek. Gunakan cursor highlight seperlunya. Hindari membaca seluruh kode di layar. Identitas mahasiswa dan logo institusi diisi sendiri dengan izin.

**Judul video:** “NusaPeta: Peta Interaktif UMKM dan Kampus dengan Streamlit dan Rekomendasi ML”.

## Rundown delapan menit

| Waktu | Segmen / visual | Poin penjelasan |
| --- | --- | --- |
| 00:00–00:35 | Pembuka; judul dan peta nasional | Perkenalkan nama/NIM. Masalah: daftar lokasi sulit dibaca tanpa konteks peta. Nyatakan ini prototipe praktikum, bukan direktori resmi. |
| 00:35–01:10 | Tujuan; empat metrik aplikasi | Tunjukkan 36 titik: 24 UMKM fiktif, 12 kampus referensi, 12 kota/kawasan. Tujuan: jelajah, filter, rekomendasi, dan ekspor. |
| 01:10–01:50 | CSV dan label data | Buka 2–3 baris CSV. Jelaskan ID, jenis, kategori, lat/lon, status, sumber. Koordinat kampus perkiraan; UMKM sintetis. Bedakan lat/lon dari urutan GeoJSON. |
| 01:50–03:10 | Demo peta langsung | Pilih Bandung: 3 titik. Klik marker kampus, lihat detail/popup. Jelaskan cluster, warna, zoom, heatmap. Atur ulang; radius 10 km dari UGM memberi 3 titik. Jarak bukan rute jalan. |
| 03:10–04:20 | Rekomendasi ML dan rumus | Atur ulang filter. Cari `kopi wifi belajar`, ubah bobot. Coba `batik tulis pewarna alami`; tampilkan kata cocok. TF-IDF mempelajari kosakata/IDF; cosine + kedekatan menentukan skor. Skor bukan probabilitas. |
| 04:20–05:10 | Arsitektur dan kode | Tampilkan diagram CSV → validasi → filter/jarak → peta + model → ekspor. Buka `core/recommender.py` dan `core/geo.py` pada fungsi utama, bukan seluruh file. Jelaskan pemisahan UI dari logika. |
| 05:10–06:20 | Bukti pengujian | Jalankan `python -m pytest -q`, perlihatkan ringkasan aktual. Tunjukkan kueri tak dikenal, CSV latitude 110 ditolak, dan ekspor berhasil. Jelaskan enam kueri sanity check bukan akurasi lapangan. |
| 06:20–07:20 | Instalasi dan deployment | Tampilkan requirements dan command run. GitHub → Create app → `app.py` → Python 3.11. Jika sudah deploy, buka URL nyata; jika belum, beri label “panduan deployment”, bukan “hasil online”. |
| 07:20–08:00 | Batasan, pengembangan, penutup | Data demo/koordinat perkiraan, ketergantungan jaringan, sesi tidak permanen, ML belum memahami sinonim. Rencana: observasi berizin, evaluasi independen, basis data. Tutup dengan tautan repo/QR milik sendiri. |

Total: 480 detik. Rekam setiap segmen terpisah agar mudah mengulang bagian yang gagal. Waktu sudah termasuk perpindahan layar; kurangi narasi jika demo berjalan lambat.

## Contoh narasi inti

### Pembuka

“Pada proyek ini saya membangun NusaPeta, aplikasi peta digital berbasis Python dan Streamlit. Pengguna dapat melihat UMKM dan kampus, menyaring lokasi, serta mendapatkan rekomendasi sederhana berdasarkan kebutuhan dan jarak. Seluruh UMKM bawaan merupakan data fiktif untuk pembelajaran.”

### Data dan etika

“Label status dan sumber membuat data contoh dapat dibedakan dari hasil observasi. Nama kampus mengacu pada institusi nyata, tetapi titik koordinat dan kata kunci hanya referensi pembelajaran. Sebelum menggunakan data riil, saya perlu meminta izin publikasi dan memverifikasi posisinya.”

### Bagian machine learning

“Model yang dipakai bukan chatbot. TF-IDF memberi bobot pada kata dalam deskripsi lokasi, lalu cosine similarity mengukur kecocokan kueri. Saya gabungkan skor teks dengan kedekatan geografis. Jika kueri tidak memiliki kata yang dikenal, aplikasi memilih tidak memberi rekomendasi daripada menampilkan hasil acak.”

### Pengujian

“Pengujian dibagi menjadi validasi data, fungsi jarak, model rekomendasi, integrasi Streamlit, dan interaksi browser. Angka yang ditampilkan adalah hasil uji pada paket ini. Hit@3 dan MRR@3 berasal dari enam kueri yang disusun berdasarkan data contoh, sehingga tidak dapat dipakai untuk mengklaim akurasi umum.”

### Penutup

“Hasilnya adalah prototipe yang dapat dijalankan dan diuji mahasiswa tanpa kunci API. Pengembangan berikutnya adalah menambah data berizin, mengevaluasi kueri independen, dan menambahkan penyimpanan terkelola. Kode, data contoh, laporan, dan petunjuk deployment tersedia pada paket proyek.”

## Urutan layar / shot list

1. Judul, nama, NIM, mata kuliah, dan tanggal.
2. Halaman awal NusaPeta pada Kontur lokal; semua filter reset.
3. File `data/lokasi.csv` dan `data/README.md`.
4. Bandung: marker kampus, popup, dan panel detail.
5. Radius UGM 10 km; lihat metrik menjadi 3.
6. Rekomendasi kopi, penyesuaian bobot, rekomendasi batik, lalu kueri tak dikenal.
7. Diagram `docs/evidence/arsitektur.png`, kode Haversine, dan fungsi recommend.
8. Terminal pytest serta `docs/evidence/ml_evaluation.json`.
9. Upload template, unggahan salah, dan satu unduhan hasil filter.
10. Form Streamlit Cloud atau URL nyata setelah deployment.
11. Slide batasan, rencana pengembangan, dan credits.

## Checklist sebelum merekam

- Jalankan aplikasi lebih dahulu; tutup tab lain dan matikan notifikasi.
- Gunakan data contoh, bukan data pribadi. Reset filter dan titik acuan ke UGM.
- Atur zoom browser agar label terbaca. Kontur lokal lebih konsisten daripada mengandalkan tile jalan.
- Siapkan template CSV valid dan salinannya dengan latitude 110. Jangan mengubah file data bawaan untuk demonstrasi error.
- Jalankan tes sebelum take; jangan mengedit terminal agar terlihat “lulus”. Bila gagal, tunjukkan dan jelaskan perbaikannya.
- Sembunyikan token GitHub, secrets, email pribadi, dan informasi akun saat merekam deployment.
- Jika jaringan/CDN bermasalah, jelaskan keterbatasan; jangan menyajikan screenshot sebagai interaksi langsung.
- Gunakan musik hanya jika memiliki izin; musik tidak diperlukan. Suara narator harus lebih jelas daripada suara latar.
- Caption angka tes mengikuti bukti terbaru, bukan angka yang dihafalkan setelah kode berubah.

## Slide penutup dan credits

Cantumkan nama anggota, pembagian tugas yang benar-benar dilakukan, URL repositori sendiri, URL Cloud nyata jika sudah ada, dan tanggal uji. Beri kredit Streamlit, Folium/Leaflet, scikit-learn, Natural Earth, serta OpenStreetMap bila mode jalan ditampilkan.

Jangan mengisi URL Cloud, hasil wawancara, identitas responden, atau hasil survei yang belum dilakukan. Rekaman final disarankan bernama `NusaPeta_Nama_NIM.mp4`.
