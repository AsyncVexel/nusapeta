# Deployment NusaPeta ke Streamlit Community Cloud

Panduan diperiksa terhadap dokumentasi resmi pada **30 November 2026**. Nama tombol, pilihan versi, dan ketentuan layanan dapat berubah. Akun GitHub dan Streamlit diperlukan; aplikasi ini tidak membutuhkan API key.

## 1. Periksa lokal lebih dahulu

```bash
python -m pip install -r requirements.txt pytest==8.4.2
python -m pytest -q
python -m streamlit run app.py
```

Pastikan peta dan metrik 36/24/12/12 muncul. Pilih Bandung, uji satu kueri ML, unggah template, dan ekspor data. Periksa `data/README.md` agar label demo tidak hilang.

## 2. Buat repositori GitHub

Buat repositori baru, misalnya `nusapeta`. Cara paling mudah adalah mengunggah **semua isi folder proyek** ke root repositori. Pertahankan `core`, `data`, `assets`, `.streamlit`, dan struktur relatifnya. Jangan hanya mengunggah `app.py`.

Alternatif melalui Git, dijalankan di folder yang berisi `app.py`:

```bash
git init
git add .
git commit -m "Tambahkan NusaPeta v1.0"
git branch -M main
git remote add origin https://github.com/USERNAME/nusapeta.git
git push -u origin main
```

Ganti `USERNAME` dengan akun Anda. Lakukan autentikasi GitHub sesuai metode Anda; jangan menaruh token di kode/CSV. Jika repo sudah diinisialisasi, sesuaikan langkah Git dan jangan menimpa riwayat tanpa memeriksa.

`.gitignore` mengecualikan `.venv/`, `.env`, dan `.streamlit/secrets.toml`. Tetap periksa hasil `git status` sebelum commit. Dataset yang dimasukkan ke repo publik akan dapat dibaca publik.

## 3. Isi form deployment

1. Buka https://share.streamlit.io dan masuk dengan GitHub.
2. Hubungkan/izinkan akses repositori sesuai layar otorisasi.
3. Klik **Create app**. Jika ditanya, pilih **Yup, I have an app**.
4. Isi repository `USERNAME/nusapeta`, branch `main`, dan **Main file path: `app.py`**.
5. Pilih subdomain yang tersedia bila diinginkan.
6. Buka **Advanced settings** → pilih **Python 3.11** untuk menyamakan versi mayor/minor dengan pengujian. Tidak ada secrets yang perlu diisi.
7. Simpan, klik **Deploy**, dan tunggu instalasi selesai. Baca log jika gagal.

Jika Anda justru mengunggah folder `nusapeta` sebagai subfolder repo, entrypoint menjadi `nusapeta/app.py`. `requirements.txt` berada bersama entrypoint dan `.streamlit/config.toml` sebaiknya ditempatkan di root repo agar konfigurasi terbaca dari working directory. **Layout root direkomendasikan** untuk menghindari kebingungan.

Community Cloud memasang dependensi dari `requirements.txt`. Dependensi sistem `packages.txt` tidak diperlukan untuk runtime proyek ini. `requirements-dev.txt` bukan file runtime yang dipasang otomatis. Jangan menambah lockfile/package-manager lain tanpa memahami prioritas deteksi dependency file.

**Jangan mengandalkan `runtime.txt` untuk memilih Python.** Pilih melalui Advanced settings. Jika pilihan 3.11 suatu hari tidak lagi tersedia, uji ulang dependensi di versi yang didukung sebelum mengganti target. Versi patch server dapat berbeda dari lingkungan uji 3.11.2.

## 4. Uji setelah deploy

| Langkah | Kriteria lulus |
| --- | --- |
| Buka URL `https://SUBDOMAIN.streamlit.app` | Aplikasi dapat dibuka di jendela privat, tanpa traceback. |
| Halaman awal | Metrik 36 titik, 24 UMKM, 12 kampus, 12 kota/kawasan. |
| Pilih Bandung | 3 titik; panel detail dan marker konsisten. |
| Coba rekomendasi batik | Batik Reka (Demo) muncul; penjelasan skor tersedia. |
| Unggah template | Dataset sesi berubah menjadi 2 titik, tanpa mengubah pengguna lain. |
| CSV dengan latitude 110 | Pesan validasi muncul, bukan crash. |
| Unduh CSV dan GeoJSON | Berkas dapat dibaca dan jumlah titik sesuai filter. |
| Buka dari ponsel | Sidebar dapat ditutup, kontrol dapat dipakai. |
| Pilih OpenStreetMap secara manual | Jalan dan atribusi terlihat ketika jaringan/provider tersedia. |

Tabel ini adalah **checklist yang harus Anda jalankan**, bukan klaim deployment telah berhasil. Rekam URL sebenarnya, waktu uji, browser, dan tangkapan layar ke laporan setelah selesai.

## 5. Pembaruan dan penyimpanan

Perubahan yang di-commit/push ke branch deployment akan diproses Cloud. Perubahan dependensi dapat memicu instalasi ulang. Periksa log dan uji ulang setelah pembaruan.

Unggahan disimpan di memori sesi; **bukan basis data permanen**. Restart, redeploy, atau berakhirnya sesi dapat menghapus keadaan. Ubah `data/lokasi.csv` di repo dan commit untuk mengganti dataset bawaan. Jangan menulis data pribadi ke repo publik; gunakan penyimpanan terkelola dengan autentikasi jika memperluas proyek.

## 6. Troubleshooting

| Masalah | Pemeriksaan |
| --- | --- |
| File not found | Path `app.py`, folder data/assets/core, kapitalisasi nama file Linux. |
| Paket gagal dipasang | Python 3.11 dipilih, isi requirements lengkap, lihat konflik di log. |
| Konfigurasi tema tidak terbaca | `.streamlit/config.toml` ada di root repositori. |
| Aplikasi kehabisan sumber daya | Kurangi dataset/ukuran unggahan, hentikan penambahan model besar, periksa log. |
| Peta kosong di jaringan kampus | Uji browser lain; periksa blokir CDN/OSM. Kontur lokal bukan jaminan offline penuh. |
| Unduhan data tampak lama | Pastikan filter dan sesi benar; refresh dengan sadar bahwa state dapat hilang. |
| Perubahan belum terlihat | Pastikan branch benar dan commit sudah di-push; baca log deployment. |

Jangan mematikan CORS atau XSRF sebagai solusi umum. Paket ini menggunakan konfigurasi keamanan default Streamlit. Jangan menambahkan kredensial ke repositori. Untuk layanan rahasia di pengembangan berikutnya, gunakan mekanisme secrets Cloud.

## 7. Sumber resmi

- Streamlit, Deploy your app: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Streamlit, App dependencies: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- Streamlit, App secrets: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
- OpenStreetMap tile policy: https://operations.osmfoundation.org/policies/tiles/

Tidak ada scraping/prefetch tile dalam aplikasi. Penggunaan tile OSM mengikuti atribusi dan kebijakan penyedia; untuk penggunaan besar pilih penyedia yang sesuai atau layanan sendiri.
