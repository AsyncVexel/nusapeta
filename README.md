# NusaPeta
## Peta interaktif UMKM & kampus Indonesia

**Paket praktikum siap dijalankan · Python 3.11 · Streamlit · Folium · scikit-learn**

NusaPeta menampilkan lokasi UMKM dan kampus pada peta, menyaringnya berdasarkan kebutuhan, lalu memberi rekomendasi berbasis kemiripan teks dan jarak. Tidak perlu API key, GPU, LLM, atau layanan berbayar.

> **Bukan direktori resmi.** Data bawaan berisi **24 UMKM fiktif + 12 kampus nyata dengan koordinat perkiraan**, di 12 kota/kawasan. Nama, deskripsi UMKM, dan lokasi usaha bukan hasil survei. Kata kunci kampus bukan informasi program resmi. Verifikasi sebelum digunakan di luar praktikum.

![Antarmuka NusaPeta](docs/evidence/tampilan_peta.png)

## 1. Fitur yang benar-benar tersedia

- Peta Folium/Leaflet: pan, zoom, marker berwarna, popup, cluster gabungan, dan heatmap.
- Basemap **Kontur lokal** dari Natural Earth; opsi peta jalan **OpenStreetMap** dengan atribusi.
- Filter nama/kata kunci literal, kota/kawasan, jenis, kategori, dan radius 1–100 km.
- Acuan jarak dari salah satu kampus atau koordinat manual; bukan GPS perangkat.
- Klik marker memperbarui panel detail; pilihan detail dan mode fokus menyorot lokasi.
- **Rekomendasi ML:** TF-IDF + cosine similarity + kedekatan Haversine; bobot dapat diubah, kata yang cocok ditampilkan, kueri tidak dikenal tidak menghasilkan rekomendasi acak.
- CSV pengguna menggantikan dataset sesi dengan validasi 2 MiB/2.000 baris.
- Ekspor CSV aman untuk spreadsheet dan GeoJSON WGS84 `[longitude, latitude]`.
- Statistik dan tabel yang mengikuti filter; tautan arah ke Google Maps sebagai layanan eksternal.
- Unit test, uji integrasi Streamlit, uji browser, kueri evaluasi, laporan DOCX/PDF, dan rundown video.

**Tidak disediakan:** computer vision, chatbot generatif, geocoding alamat, deteksi posisi perangkat, routing jalan internal, prediksi omzet, atau basis data permanen. Pilihan integrasi AI/ML pada proyek ini adalah rekomendasi berbasis konten.

## 2. Instalasi dan menjalankan

### Prasyarat

- Python **3.11.x**. Paket diuji pada Python 3.11.2; gunakan patch keamanan 3.11 terbaru yang tersedia di mesin Anda.
- Terminal, browser modern, dan internet untuk instalasi. Peta OSM dan beberapa aset web/CDN membutuhkan internet saat digunakan.
- RAM 2 GB atau lebih disarankan untuk praktikum kecil, bukan hasil benchmark atau jaminan kapasitas.
- Ekstrak ZIP, lalu buka terminal di folder **`nusapeta`**, yaitu folder yang berisi `app.py`.

### Windows — PowerShell / Command Prompt

```powershell
cd nusapeta
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Perintah ini tidak membutuhkan aktivasi PowerShell atau perubahan execution policy. Jika Python Launcher `py` tidak tersedia, gunakan `python` setelah memastikan `python --version` menunjukkan 3.11.

### macOS / Linux

```bash
cd nusapeta
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jika perintah Python di sistem adalah `python3`, cek versinya lalu sesuaikan. Pada beberapa distro Linux, paket sistem `python3-venv` perlu dipasang oleh administrator.

Buka **http://localhost:8501**. Hentikan aplikasi dengan **Ctrl+C**. Jika port dipakai aplikasi lain:

```bash
python -m streamlit run app.py --server.port 8502
```

Semua perintah berikut mengasumsikan lingkungan virtual telah aktif. Pada Windows tanpa aktivasi, ganti `python` dengan `.\.venv\Scripts\python.exe`.

## 3. Demo lima menit

1. Halaman awal menampilkan 36 titik, 24 UMKM, 12 kampus, dan 12 kota/kawasan.
2. Pilih **Bandung** pada Kota / kawasan. Hasil menjadi 3 titik. Hijau adalah UMKM, jingga adalah kampus; kelompok campuran berwarna hijau dengan tepi jingga.
3. Klik marker kampus. Panel detail berubah. Klik marker yang sudah terpilih untuk mempertahankan popup setelah sinkronisasi.
4. Klik **Atur ulang filter**. Buka **Titik acuan & radius**, pilih UGM, aktifkan radius 10 km. Tersisa 3 titik di kawasan Sleman.
5. Atur ulang filter. Buka **Rekomendasi ML**, ketik `batik tulis pewarna alami`; Batik Reka (Demo) muncul pertama. Coba `kopi wifi belajar` dan ubah bobot teks.
6. Coba `xyzzzy987654`. Aplikasi memberi pesan tidak ada kecocokan, bukan mengarang rekomendasi.
7. Buka **Data & ekspor**, unduh CSV/GeoJSON. Unduh template, lalu pilih **Unggah CSV** untuk menguji dua baris contoh.
8. Ubah latitude pada template menjadi `110`. Unggah lagi: data ditolak dengan pesan koordinat tidak wajar. Kembali ke **Data contoh** untuk memulihkan demo.

## 4. Struktur proyek

```text
nusapeta/
  app.py                       # Antarmuka Streamlit
  requirements.txt             # Dependensi runtime terpin
  requirements-dev.txt         # Pengujian dan pembuat dokumen
  pytest.ini
  .streamlit/config.toml       # Tema dan batas unggahan
  .github/workflows/tests.yml  # CI unit/integrasi dan evaluasi ML
  core/
    data.py                    # Validasi, filter, ekspor
    geo.py                     # Haversine dan radius
    maps.py                    # Folium, cluster, popup aman
    recommender.py             # TF-IDF + cosine + jarak
  data/
    lokasi.csv                 # 36 titik demo
    template_lokasi.csv        # Template 2 baris
    evaluation_queries.json    # 6 kueri sanity check
    basemap.geojson            # Kontur lokal Natural Earth
    README.md                  # Asal-usul dan etika data
  assets/
    style.css
    compass.svg
    fonts/                     # Font untuk PDF, bukan dependensi web
  tests/                       # Unit dan integrasi Streamlit
  tools/
    create_sample_data.py
    evaluate_ml.py
    browser_smoke.py
    build_documents.py
  docs/
    LAPORAN_PROYEK.md/.docx/.pdf
    VIDEO_PRESENTASI.md/.docx/.pdf
    DEPLOYMENT.md
    PENGUJIAN.md
    KAMUS_DATA.md
    evidence/                  # Hasil tes dan tangkapan layar nyata
  LICENSE
  THIRD_PARTY_NOTICES.md
```

## 5. Format data

CSV UTF-8, delimiter koma, desimal memakai titik. Kolom wajib:

```text
id,nama,jenis,kategori,kota,provinsi,latitude,longitude,
deskripsi,status_data,sumber
```

Header pada file harus satu baris; contoh di atas dibungkus hanya untuk keterbacaan. `alamat` dan `kata_kunci` opsional. Jangan membuat CSV sendiri dari contoh terbungkus: gunakan `data/template_lokasi.csv`.

- `jenis`: `UMKM` atau `Kampus`.
- `status_data`: `Contoh sintetis`, `Referensi kampus`, atau `Data pengguna`.
- ID unik, 1–40 karakter `[A-Za-z0-9_-]`.
- Latitude −11,5…6,5; longitude 94…141,5. Pagar kotak ini **tidak membuktikan** titik berada di Indonesia.
- Nilai wajib kosong, NaN/infinity, ID duplikat, encoding salah, dan data terlalu besar ditolak. Kolom tambahan diabaikan dengan peringatan.
- Unggahan mengganti dataset **hanya untuk sesi pengguna**. Tidak ditulis ke berkas oleh aplikasi; bukan sistem pengumpulan data permanen.

Rincian: [Kamus data](docs/KAMUS_DATA.md) dan [provenance](data/README.md).

## 6. Cara kerja ML

Model mempelajari kosakata serta IDF dari seluruh dataset aktif, bukan dari internet. Teks terdiri atas nama, jenis, kategori, kota, provinsi, deskripsi, dan kata kunci. Unigram/bigram, normalisasi huruf kecil, dan stopword sederhana dipakai sebelum cosine similarity.

```text
kedekatan = 1 / (1 + jarak_km / 5)
skor = bobot_teks * cosine + (1 - bobot_teks) * kedekatan
```

Bobot awal 0,75. Hanya kandidat yang lolos filter dan memiliki kemiripan teks positif yang dirangking, termasuk ketika bobot teks nol. Hasil seri diurutkan menurut jarak, lalu ID. Skor **bukan probabilitas, rating, atau akurasi**. Sistem belum memahami sinonim/semantik mendalam. Indeks disimpan per sesi; cache bersama hanya digunakan untuk data contoh.

## 7. Pengujian

Tes inti tidak memerlukan browser, API peta, atau akses tile:

```bash
python -m pip install -r requirements.txt pytest==8.4.2
python -m pytest -q --junitxml=docs/evidence/junit.xml
python tools/evaluate_ml.py
```

Uji browser opsional, jalankan server terlebih dahulu di terminal lain:

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tools/browser_smoke.py
```

Linux mungkin perlu `python -m playwright install-deps chromium` dengan izin administrator. Uji browser menggunakan **Kontur lokal**, tidak melakukan scraping tile OSM. Hasil, cakupan, dan batas pengujian terdapat di [PENGUJIAN.md](docs/PENGUJIAN.md). Enam kueri evaluasi adalah sanity check pada data sintetis, bukan benchmark independen.

## 8. Deployment Streamlit Community Cloud

Ringkasan: unggah **isi folder `nusapeta`** ke root repositori GitHub → buka https://share.streamlit.io → **Create app** → pilih repo dan branch `main` → Main file path **`app.py`** → Advanced settings: **Python 3.11** → Deploy.

`requirements.txt`, `.streamlit/config.toml`, `core/`, `data/`, dan `assets/` harus ikut. Tidak memerlukan secrets atau `packages.txt` untuk runtime proyek ini. Jangan unggah `.venv/`, data pribadi, `.env`, atau `secrets.toml`. Panduan rinci, langkah Git, uji setelah deploy, dan troubleshooting: [DEPLOYMENT.md](docs/DEPLOYMENT.md).

**Status paket:** telah diuji lokal; belum dipublikasikan ke akun GitHub/Streamlit Cloud milik Anda. URL online baru tersedia setelah Anda melakukan deployment. Jangan mencantumkan URL contoh sebagai hasil deployment nyata.

## 9. Laporan dan video

- [Laporan DOCX](docs/LAPORAN_PROYEK.docx) untuk diisi identitas mahasiswa/dosen dan disesuaikan.
- [Laporan PDF](docs/LAPORAN_PROYEK.pdf) siap baca; sumbernya [Markdown](docs/LAPORAN_PROYEK.md).
- [Rundown video 8 menit](docs/VIDEO_PRESENTASI.md), juga DOCX/PDF. Ini rencana segmen dan poin narasi, **bukan rekaman video jadi**.
- Untuk membuat ulang dokumen setelah mengedit Markdown:

```bash
python -m pip install -r requirements-dev.txt
python tools/build_documents.py
```

Generator membuat DOCX modern dan PDF dari Markdown yang sama. Font PDF lokal disertakan; tidak membutuhkan Microsoft Word, LibreOffice, atau Pandoc. Mengedit DOCX secara langsung tidak memperbarui Markdown; jangan jalankan ulang generator jika ingin mempertahankan edit DOCX tersebut.

## 10. Batasan dan troubleshooting

| Gejala | Tindakan |
| --- | --- |
| `ModuleNotFoundError` | Pakai interpreter `.venv` yang sama saat pip install dan saat menjalankan. |
| `streamlit` tidak dikenali | Gunakan `python -m streamlit run app.py`. |
| Peta kontur terlihat tetapi jalan tidak ada | Itu mode Kontur lokal. Pilih OpenStreetMap untuk jalan. |
| Peta/ikon tidak muncul | Periksa internet, pemblokiran CDN, konsol browser; refresh. Kontur lokal mengurangi ketergantungan tile tetapi bukan paket offline penuh. |
| Filter kosong | Periksa jenis lokasi, kota, kategori, dan radius; klik Atur ulang filter. |
| CSV Excel ditolak | Simpan CSV UTF-8 dengan koma, bukan CSV titik-koma atau XLSX. |
| Unggahan hilang setelah sesi berakhir | Perilaku yang diharapkan; ekspor sebelum keluar atau gunakan basis data pada pengembangan lanjutan. |
| Perubahan kode modul belum tampil | Hentikan dan jalankan ulang server; browser dapat mempertahankan sesi lama. |
| Dependensi Cloud gagal | Pilih Python 3.11, cek path entrypoint/requirements dan log. |

Jarak adalah great-circle pada model bola bumi, bukan rute jalan/waktu tempuh. Kontur skala kecil bukan batas resmi. Heatmap menggambarkan **kepadatan sampel**, bukan potensi ekonomi. Tautan arah membuka Google Maps dan mengirim titik tujuan ke layanan tersebut. OSM/CDN menerima permintaan jaringan normal browser. Jangan mengunggah alamat rumah, kontak pribadi, atau data tanpa izin.

## 11. Latihan pengembangan mahasiswa

1. Kumpulkan 10 titik dengan izin, dokumentasikan sumber/tanggal, lalu uji melalui template.
2. Tambahkan sinonim bahasa Indonesia dan bandingkan dengan baseline pada kueri baru.
3. Buat label relevansi oleh dua penilai; pisahkan kueri pengembangan dari kueri uji.
4. Tambahkan SQLite/PostgreSQL dan autentikasi hanya jika kebutuhan penyimpanan benar-benar ada.
5. Ukur waktu respons pada beberapa ukuran dataset; jangan menganggap batas 2.000 baris adalah jaminan performa.

Kode: MIT. Data sintetis: CC0. Natural Earth: domain publik. Atribusi dan lisensi lainnya tersedia di `THIRD_PARTY_NOTICES.md`.
