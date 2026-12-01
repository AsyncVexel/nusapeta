# Pengujian NusaPeta

## 1. Status hasil yang benar-benar dijalankan

Pengujian lokal pada **30 November 2026**, Linux x86-64, Python **3.11.2**. Versi paket tercatat dalam `docs/evidence/environment.json`.

| Kelompok | Hasil aktual | Bukti |
| --- | --- | --- |
| Unit + integrasi Python/Streamlit | **81 passed**, 0 failed | `pytest.txt`, `junit.xml` |
| Browser Chromium | **11 pemeriksaan lulus**, tanpa page-level JavaScript error yang tercatat | `browser_smoke.json`, `browser_smoke.txt` |
| Evaluasi rekomendasi sintetis | 6 kueri; Hit@3 = **1,000**, MRR@3 = **1,000** | `ml_evaluation.json` |
| Deployment Community Cloud | **Belum dijalankan** pada akun pengguna | Checklist di `DEPLOYMENT.md` |
| Uji pengguna / akurasi lapangan | **Belum dilakukan** | Tidak ada klaim survei atau validasi lapangan |

Waktu eksekusi suite tercatat di log pytest. Itu bukan SLA/waktu respons aplikasi. Hasil berikut tidak menjamin performa pada perangkat lain, keamanan menyeluruh, ketersediaan provider peta, atau perilaku semua browser.

## 2. Reproduksi tes otomatis

Di folder yang berisi `app.py`:

```bash
python -m pip install -r requirements.txt pytest==8.4.2
python -m pytest -q --junitxml=docs/evidence/junit.xml
python tools/evaluate_ml.py
```

Pada Windows tanpa aktivasi venv, gunakan `.\.venv\Scripts\python.exe` sebagai pengganti `python`. Tes inti tidak memanggil layanan peta. `AppTest` mengeksekusi logika Streamlit tetapi tidak merender Leaflet di browser; karena itu uji browser terpisah tetap diperlukan.

### Cakupan 81 tes

| Berkas | Jumlah | Yang diperiksa |
| --- | --- | --- |
| `test_data.py` | 34 | Data contoh, skema, ID/kolom duplikat, field kosong, batas ukuran/baris, UTF-8, lat/lon, pencarian literal, filter, ekspor aman. |
| `test_geo.py` | 13 | Jarak identik nol, satu derajat ekuator, simetri, antipodal, koordinat acuan invalid, radius, tidak memutasi input. |
| `test_recommender.py` | 18 | Relevansi dasar, determinisme, formula skor, batas skor, filter kandidat, abstain, parameter tidak valid. |
| `test_maps.py` | 9 | Escape HTML/template JS, tautan arah numerik, kontur lokal, atribusi OSM, heatmap, radius, fokus, regresi maxZoom. |
| `test_app.py` | 7 | Metrik awal, filter Bandung, jenis kosong, pencarian/reset, radius, kueri tidak dikenal, mode peta/heatmap. |

Kasus parametrik dihitung sebagai tes terpisah oleh pytest. Tidak ada laporan coverage persentase karena alat coverage tidak dijalankan. Workflow GitHub Actions menjalankan suite inti dan evaluasi ML, bukan browser.

## 3. Reproduksi uji browser

Terminal pertama:

```bash
python -m streamlit run app.py
```

Terminal kedua:

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tools/browser_smoke.py
```

Linux dapat memerlukan dependensi sistem Chromium. Gunakan `python -m playwright install-deps chromium` dengan izin administrator bila diperlukan. Default URL `http://127.0.0.1:8501`; untuk port lain gunakan `--url http://127.0.0.1:8502`.

Pada sandbox penyusunan paket, dependensi browser tersedia pada direktori lokal dan proxy sertifikat memerlukan flag **`--ignore-https-errors` khusus konteks pengujian**. Flag tersebut tercatat di hasil JSON; tidak dipakai oleh server aplikasi dan bukan rekomendasi mematikan validasi HTTPS produksi. Mesin biasa sebaiknya menjalankan perintah tanpa flag.

### Sebelas pemeriksaan browser yang lulus

1. HTTP berhasil, Leaflet/cluster terlihat, metrik 36/24/12/12, iframe tinggi 440 px.
2. Filter Bandung menghasilkan 3 titik dan 3 marker individual.
3. Klik marker kampus memperbarui detail; klik ulang membuka popup yang benar.
4. Kueri batik menempatkan Batik Reka (Demo) pertama.
5. Kueri tidak dikenal menghasilkan pesan tanpa kecocokan, tanpa kartu palsu.
6. Unduhan CSV dan GeoJSON dapat diparse, masing-masing 36 titik, urutan lon-lat benar.
7. Template unggahan mengganti dataset sesi menjadi 2 titik.
8. Input HTML dan interpolasi template literal Folium dinetralkan; payload tidak dieksekusi.
9. Latitude 110 ditolak dengan pesan validasi.
10. Kembali ke Data contoh memulihkan 36 titik tanpa exception Streamlit.
11. Viewport 390×844 memuat judul/metrik, sidebar dapat ditutup sepenuhnya, dan tidak menimbulkan overflow horizontal dokumen.

Uji mobile ini hanya smoke test tata letak, bukan sertifikasi aksesibilitas atau pengujian sentuhan lengkap. Browser menggunakan basemap lokal. Tidak menguji tile OSM secara otomatis, tidak melakukan prefetch/scraping, tidak mengikuti tautan arah eksternal, dan tidak menguji concurrency.

## 4. Evaluasi ML yang jujur

Enam kueri dan ID relevan disimpan di `data/evaluation_queries.json`. Data serta label dibuat oleh penyusun dari skenario yang sama, tanpa holdout independen.

- **Hit@3**: proporsi kueri dengan minimal satu ID relevan pada tiga hasil teratas.
- **MRR@3**: rata-rata `1/rank` untuk hasil relevan pertama dalam top-3; nol jika tidak ada.
- Konfigurasi: `top_k=3`, bobot teks 0,75, skala jarak 5 km. Acuan berbeda per kasus dan tersimpan di JSON.
- Hasil paket: semua 6 kueri memiliki hasil relevan di peringkat 1; Hit@3 dan MRR@3 sama-sama 1,000.

**Jangan menuliskan “akurasi AI 100%”.** Angka ini hanya mengonfirmasi konsistensi enam skenario mudah yang dipilih sendiri. Tidak mengukur kualitas semua hasil, generalisasi, kepuasan pengguna, penanganan sinonim, atau kebenaran lokasi.

Pengembangan evaluasi: kumpulkan minimal 20–30 kueri alami baru, buat label relevansi oleh dua penilai, pisahkan kueri tuning dan uji, bandingkan bobot 1,0 (teks saja), 0,75, dan baseline jarak. Laporkan Hit@k, MRR@k, Precision@k, serta contoh kegagalan tanpa memilih hanya kasus yang berhasil.

## 5. Matriks uji manual untuk mahasiswa

Mulai dari sesi baru atau reset filter, pilih acuan UGM dan bobot 0,75. Isi kolom hasil sendiri; baris ini adalah prosedur, bukan tambahan hasil uji yang sudah diklaim.

| ID | Langkah | Hasil yang diharapkan |
| --- | --- | --- |
| M01 | Buka aplikasi | Empat metrik 36/24/12/12 dan data berlabel contoh. |
| M02 | Kota Bandung + UMKM + Kuliner | Hanya `U-BDG-01`. |
| M03 | Hapus semua pilihan jenis | Hasil kosong, pesan jelas, tanpa crash. |
| M04 | Radius UGM 10 km | 3 titik kawasan Sleman. |
| M05 | Query `batik tulis pewarna alami` | Batik Reka pertama pada filter seluruh data. |
| M06 | Query `xyzzzy987654` | Tidak ada rekomendasi acak. |
| M07 | Unggah template | 2 baris tampil, data bawaan tidak berubah permanen. |
| M08 | ID duplikat / latitude 110 | Ditolak, tidak ada baris dibuang diam-diam. |
| M09 | Data & ekspor, unduh CSV/GeoJSON | Jumlah sama dengan filter; GeoJSON lon-lat. |
| M10 | Pilih OSM secara manual | Tile dan atribusi terlihat jika jaringan/provider mengizinkan. |
| M11 | Putus koneksi setelah instalasi | Catat fitur yang tetap berjalan dan yang memerlukan CDN/tile; jangan klaim offline penuh. |
| M12 | Buka Cloud setelah deployment | Ulangi M01–M10 dan catat URL/waktu/browser sebenarnya. |

Template pencatatan: `ID | Tanggal | Browser/OS | Langkah aktual | Hasil aktual | Lulus/Gagal | Bukti | Catatan perbaikan`.

## 6. Perbaikan yang ditemukan selama pengujian

- **MarkerCluster tanpa tile:** Folium 0.20 menerapkan parameter zoom tertentu ke TileLayer, sehingga map tanpa tile membutuhkan `m.options.update(min_zoom=3, max_zoom=18)` secara eksplisit. Uji regresi ditambahkan.
- **Marker bertumpuk antartipe:** cluster terpisah untuk UMKM/kampus dapat saling menutupi pada zoom nasional. Diganti satu cluster gabungan dengan penanda dua warna.
- **Keamanan teks Folium:** escape HTML saja belum cukup untuk template literal JavaScript. Karakter dolar, backtick, dan backslash pada teks peta juga dinetralkan menjadi entity.
- **Sidebar mobile:** lebar paksa CSS dapat menyisakan strip sidebar setelah ditutup. Lebar asli Streamlit dipertahankan dan tes menunggu animasi sampai sidebar sepenuhnya keluar layar.
- **Urutan DOM marker:** urutan elemen dapat berubah saat animasi cluster; tes browser memilih ikon kampus, bukan mengasumsikan indeks DOM tetap.

## 7. Bukti dan batas kesimpulan

Bukti tersedia di `docs/evidence`: log pytest, JUnit XML, versi lingkungan, hasil browser JSON, evaluasi ML, serta screenshot peta/rekomendasi/mobile. Tangkapan layar berasal dari aplikasi yang dijalankan, bukan mockup.

Yang **belum diuji**: deployment di akun pengguna, validitas koordinat lapangan, beban banyak pengguna, semua kombinasi 2.000 baris, routing eksternal, semua browser/perangkat, dan audit keamanan menyeluruh. Paket siap praktikum, bukan layanan produksi yang sudah tersertifikasi.
