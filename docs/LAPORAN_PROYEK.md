# Laporan Proyek NusaPeta

## Ringkasan eksekutif

NusaPeta adalah aplikasi peta digital interaktif berbasis Python untuk mempelajari persebaran UMKM dan kampus di Indonesia. Antarmuka Streamlit mengintegrasikan peta Folium, filter data, jarak Haversine, dan rekomendasi berbasis konten menggunakan TF-IDF serta cosine similarity. Proyek dirancang agar mahasiswa dapat menjalankan, memahami, mengubah, dan menguji aplikasi tanpa kunci API atau GPU.

Paket menyediakan 36 titik pada 12 kota/kawasan: 24 UMKM fiktif dan 12 kampus nyata dengan koordinat perkiraan. Seluruh data demo diberi status dan sumber. Data tersebut bukan hasil survei lapangan, bukan direktori resmi, dan tidak boleh dipakai untuk keputusan penting tanpa verifikasi.

Hasil lokal: **81 tes unit/integrasi lulus**, **11 pemeriksaan browser lulus**, dan enam kueri sanity check rekomendasi menghasilkan Hit@3 serta MRR@3 sebesar 1,000. Hasil terakhir hanya berlaku untuk enam kueri sintetis yang disusun berdasarkan data contoh; bukan klaim akurasi umum. Deployment ke akun Streamlit Cloud pengguna belum dilakukan, tetapi prosedur dan checklist disertakan.

**Luaran:** kode lengkap, CSV/GeoJSON yang dapat diekspor, data contoh, pengujian otomatis, bukti eksekusi, panduan instalasi/deployment, laporan DOCX/PDF, dan rundown video delapan menit.

**Kata kunci:** peta digital, UMKM, kampus, Streamlit, Folium, TF-IDF, rekomendasi berbasis konten.

### Identitas yang perlu dilengkapi mahasiswa

- Nama / NIM: [isi sendiri].
- Program studi / institusi / mata kuliah: [isi sendiri].
- Dosen pengampu / anggota kelompok: [isi sendiri].
- Repositori GitHub dan URL Cloud: [isi setelah dibuat; jangan memakai URL fiktif].
- Tanggal penyusunan paket: 30 November 2026. Tanggal pengujian tambahan: [isi bila ada].

<!-- pagebreak -->

## 1. Pendahuluan

### 1.1 Latar belakang

Daftar lokasi dalam tabel tidak selalu memperlihatkan hubungan geografis. Peta membantu pengguna melihat lokasi, kelompok titik, dan kedekatan relatif. Pada konteks pembelajaran, hubungan UMKM dengan kawasan kampus dapat digunakan sebagai skenario pencarian tempat belajar, kebutuhan jasa, produk lokal, atau peluang kolaborasi. Proyek ini tidak mengukur hubungan ekonomi nyata; titik digunakan untuk mempelajari proses pembangunan aplikasi geospasial.

Integrasi rekomendasi sederhana memberi kesempatan mempelajari representasi teks, pemeringkatan, dan evaluasi tanpa bergantung pada layanan AI komersial. Pemisahan logika dari antarmuka membuat fungsi dapat diuji secara mandiri.

### 1.2 Rumusan masalah

1. Bagaimana menyajikan lokasi UMKM/kampus dalam peta yang dapat difilter dan dijelajahi?
2. Bagaimana menghasilkan rekomendasi yang dapat dijelaskan dari kata kunci dan jarak?
3. Bagaimana memvalidasi data, menangani kondisi kosong, dan menyediakan ekspor yang dapat digunakan ulang?
4. Bagaimana membuat proyek yang mudah direproduksi mahasiswa dan siap dideploy?

### 1.3 Tujuan dan ruang lingkup

Tujuan proyek adalah menghasilkan prototipe yang dapat dijalankan lokal, diuji otomatis, dan disiapkan untuk Streamlit Community Cloud. Lingkup meliputi pembacaan CSV, visualisasi titik, filter, rekomendasi, detail lokasi, serta ekspor. Computer vision tidak digunakan karena kebutuhan sudah dipenuhi oleh peta digital dan ML berbasis konten.

Di luar lingkup: survei usaha, verifikasi alamat, GPS browser, geocoding otomatis, perhitungan rute jalan, prediksi omzet, chatbot, autentikasi, dan penyimpanan permanen. Tautan Google Maps hanya membuka layanan eksternal; aplikasi tidak menghitung rute itu sendiri.

## 2. Kebutuhan sistem

| Kode | Kebutuhan | Kriteria penerimaan |
| --- | --- | --- |
| F01 | Peta interaktif | Pan, zoom, marker, popup, cluster, dan legenda tersedia. |
| F02 | Filter konsisten | Filter kota/jenis/kategori/teks/radius memengaruhi peta, tabel, metrik, dan kandidat ML. |
| F03 | Rekomendasi | Hasil memiliki skor dan kata cocok; kueri tanpa kosakata tidak diberi hasil acak. |
| F04 | Unggah data | CSV valid mengganti dataset sesi; data invalid ditolak dengan pesan. |
| F05 | Ekspor | CSV dan GeoJSON dapat dibaca; urutan koordinat GeoJSON benar. |
| N01 | Reproduksibilitas | Dependensi terpin, data bawaan, perintah run/test, serta bukti tersedia. |
| N02 | Transparansi | Status demo, asumsi jarak, keterbatasan ML, dan asal data terlihat. |
| N03 | Keamanan dasar | Batas unggahan, escape teks peta, proteksi formula CSV, tanpa secrets hard-coded. |

Target pengembangan menggunakan Python 3.11.x dan browser modern. RAM 2 GB atau lebih merupakan saran praktikum, bukan hasil benchmark. Internet diperlukan untuk instalasi, deployment, OSM, dan sebagian aset web/CDN.

## 3. Data dan etika penggunaan

### 3.1 Komposisi dataset

Data bawaan berisi 24 UMKM sintetis dan 12 kampus referensi, tersebar pada Medan, Padang, Palembang, Jakarta Timur, Bandung, Sleman, Surabaya, Denpasar, Pontianak, Samarinda, Makassar, dan Jayapura. Terdapat 5 kategori: Kuliner, Kerajinan, Jasa, Fesyen, dan Pendidikan.

Nama UMKM diakhiri `(Demo)`. Posisi UMKM dibuat dengan offset deterministik dari titik perkiraan kawasan kampus. Nama kampus mengacu pada institusi nyata; URL institusi pada kolom sumber hanya menjadi referensi nama, bukan bukti koordinat atau informasi program resmi. Kata kunci riset/program juga merupakan skenario pembelajaran.

Kontur lokal berasal dari Natural Earth 1:110m, domain publik [R5]. Kontur tidak memuat semua pulau kecil dan bukan batas administratif presisi. Opsi OpenStreetMap menggunakan tile daring dengan atribusi sesuai kebijakan penyedia [R6]. Tidak ada tile yang diunduh massal atau dimasukkan ke ZIP.

### 3.2 Skema dan aturan validasi

| Atribut | Peran | Aturan utama |
| --- | --- | --- |
| id | Identitas stabil | Unik, 1–40 karakter huruf/angka/garis bawah/tanda hubung. |
| nama, jenis, kategori | Identitas dan klasifikasi | Jenis hanya UMKM/Kampus; tidak boleh kosong. |
| kota, provinsi | Label kawasan | Teks referensi, tidak divalidasi terhadap poligon. |
| latitude, longitude | Koordinat WGS84 | Angka hingga; pagar lat −11,5…6,5, lon 94…141,5. |
| deskripsi, kata_kunci | Dokumen fitur ML | Deskripsi wajib; kata_kunci opsional. |
| status_data, sumber | Provenance | Status enum dan sumber wajib; label bukan verifikasi otomatis. |
| alamat | Catatan posisi | Opsional; contoh bukan alamat usaha nyata. |

Batas input adalah 2 MiB dan 2.000 baris. Header duplikat, ID duplikat, nilai wajib kosong, koordinat NaN/infinity, serta format salah ditolak. Seluruh file ditolak jika invalid; tidak ada baris yang dibuang diam-diam. Koordinat sama hanya menghasilkan peringatan karena beberapa lokasi dapat berbagi gedung. Rincian panjang karakter terdapat di `docs/KAMUS_DATA.md` dan `core/data.py`.

Pagar koordinat hanya memeriksa kewajaran. Sebagian negara tetangga juga berada di dalam kotak tersebut. Validasi ini tidak membuktikan lokasi berada di Indonesia atau cocok dengan label kota/provinsi.

### 3.3 Privasi dan keberlanjutan data

Unggahan dan model berada di memori sesi pengguna. Kode aplikasi tidak menulis unggahan ke disk atau membagikannya sebagai dataset global. Cache bersama hanya digunakan untuk data contoh. Keadaan sesi dapat hilang setelah refresh/restart atau sesi berakhir.

Sebelum memakai data riil, mahasiswa perlu meminta izin publikasi lokasi usaha, mencatat sumber/tanggal, menghindari alamat rumah/kontak pribadi, dan menyediakan cara koreksi data. Untuk produksi diperlukan penyimpanan terkelola, kontrol akses, audit, dan kebijakan retensi. Browser tetap melakukan permintaan normal ke CDN/OSM; tautan arah mengirim koordinat tujuan ke Google Maps saat dibuka.

## 4. Rancangan sistem

### 4.1 Arsitektur

![Arsitektur NusaPeta](evidence/arsitektur.png)

Gambar 1. Data tervalidasi menjadi sumber tunggal untuk peta, rekomendasi, statistik, dan ekspor. Model disimpan per sesi.

Alur: pengguna memilih data contoh atau unggahan; validator menormalkan dan memeriksa CSV; filter membentuk kandidat; Haversine menambahkan jarak; Folium menyajikan peta dan panel detail; TF-IDF memeringkat kandidat; pengguna mengunduh hasil yang sama dengan filter aktif.

| Modul | Tanggung jawab | Alasan dipisah |
| --- | --- | --- |
| app.py | Widget, state, halaman, dan orkestrasi | UI dapat diubah tanpa mengubah matematika. |
| core/data.py | Load, validasi, filter, CSV/GeoJSON | Aturan data dapat diuji tanpa browser. |
| core/geo.py | Haversine, validasi acuan, radius | Perhitungan terpusat dan konsisten. |
| core/recommender.py | Fit TF-IDF dan pemeringkatan | Memisahkan fitur ML dari antarmuka. |
| core/maps.py | Peta, ikon, cluster, popup aman | Detail geospasial dan sanitasi terisolasi. |
| tests/ dan tools/ | Reproduksi tes, evaluasi, dokumen | Bukti dapat dihasilkan ulang. |

### 4.2 Rancangan antarmuka

Sidebar menyediakan sumber data, pencarian literal, kota, jenis, kategori, acuan/radius, dan reset. Area utama menampilkan empat metrik serta tab Jelajah peta, Rekomendasi ML, Data & ekspor, dan Tentang proyek. Hijau menandai UMKM dan jingga kampus. Cluster campuran memakai hijau dengan tepi jingga; angkanya adalah jumlah titik, bukan nilai ekonomi.

Panel detail dapat dipilih melalui dropdown atau klik marker. Klik pertama pada marker lain menyinkronkan state dan dapat memuat ulang peta; klik pada marker terpilih mempertahankan popup. Mode fokus memusatkan tampilan pada lokasi terpilih.

### 4.3 Keputusan teknologi

Streamlit dipilih untuk pengembangan UI Python cepat dan jalur deployment yang sederhana. Folium menyediakan interaksi Leaflet tanpa menulis aplikasi JavaScript penuh. pandas/NumPy menangani data dan jarak secara vektorisasi. scikit-learn menyediakan baseline teks yang kecil, deterministik, dan dapat dijelaskan [R3]. Tidak ada model generatif besar atau panggilan API tersembunyi.

## 5. Metode rekomendasi dan jarak

### 5.1 Representasi konten

Dokumen lokasi dibentuk dari nama, jenis, kategori, kota, provinsi, deskripsi, dan kata kunci. `TfidfVectorizer` memakai huruf kecil, normalisasi aksen, stopword sederhana bahasa Indonesia, unigram + bigram, sublinear term frequency, dan maksimum 12.000 fitur. Kosakata serta IDF dipelajari dari seluruh dataset aktif; kueri hanya ditransformasikan dengan indeks itu.

Dengan smoothing dan sublinear TF, bobot mengikuti bentuk:

```text
idf(t) = log((1 + N) / (1 + df(t))) + 1
sublinear_tf(t, d) = 1 + log(tf(t, d)), jika tf > 0
v(d) = normalisasi_L2(sublinear_tf * idf)
cosine(q, d) = dot(v(q), v(d))
```

Model ini adalah baseline information retrieval / ML berbasis konten, bukan classifier terawasi. Tidak ada label kualitas usaha, target omzet, atau training neural network. Ia cocok untuk mengajarkan representasi fitur dan rekomendasi, tetapi tidak memahami semua sinonim atau maksud pengguna.

### 5.2 Jarak Haversine

Latitude/longitude diubah menjadi radian. Dengan R = 6.371,0088 km:

```text
a = sin²(delta_lat/2)
    + cos(lat1) * cos(lat2) * sin²(delta_lon/2)
d = 2 * R * asin(sqrt(clip(a, 0, 1)))
```

Jarak ini adalah great-circle pada model bola bumi. Ia tidak mempertimbangkan jalan, sungai, kemacetan, transportasi, atau akses masuk kampus. Acuan dipilih manual atau dari kampus; tidak membaca lokasi perangkat.

### 5.3 Skor gabungan dan abstention

```text
kedekatan = 1 / (1 + d_km / 5)
skor = w * cosine + (1 - w) * kedekatan
```

Bobot awal w = 0,75. Kedekatan bernilai 1 pada jarak nol dan 0,5 pada jarak 5 km. Skala 5 km dipilih sebagai parameter demonstrasi, bukan parameter yang telah divalidasi pengguna.

Hanya kandidat yang lolos semua filter sidebar dan memiliki cosine positif yang dirangking. Ketentuan kecocokan kata tetap berlaku saat w = 0. Jika kueri kosong, tidak memiliki kosakata yang dikenal, atau tidak cocok dengan kandidat, model mengembalikan hasil kosong dengan pesan jelas. Hasil seri diurutkan berdasarkan jarak lalu ID agar deterministik. Hingga tiga kata/bigram dengan kontribusi tertinggi ditampilkan sebagai penjelasan.

**Interpretasi:** skor bukan probabilitas, rating, akurasi, atau ukuran kelayakan usaha. Hasil teratas merupakan kecocokan menurut dokumen dan acuan yang sedang dipakai, bukan jaminan rekomendasi terbaik di dunia nyata.

## 6. Implementasi

### 6.1 Alur kode inti

Cuplikan berikut menunjukkan penggunaan modul tanpa Streamlit. Kode lengkap yang dapat dijalankan tersedia dalam folder proyek, bukan hanya cuplikan laporan.

```python
from core.data import load_locations, filter_locations
from core.geo import with_distances
from core.recommender import ContentRecommender

data = load_locations("data/lokasi.csv").data
candidates = filter_locations(data, city="Bandung")
candidates = with_distances(candidates, (-7.7714, 110.3775))
model = ContentRecommender.fit(data)
result = model.recommend(
    "kopi wifi belajar",
    origin=(-7.7714, 110.3775),
    candidate_ids=candidates["id"].tolist(),
    text_weight=0.75, top_k=3,
)
print(result[["nama", "skor_total", "jarak_km"]])
```

### 6.2 State, peta, dan ekspor

Dataset diberi signature berbasis isi; perubahan data membangun ulang model sesi dan widget terkait. Peta memakai satu cluster gabungan agar jenis lokasi tidak saling menutupi. Mode kontur menggunakan GeoJSON lokal; OSM memerlukan jaringan. Batas maxZoom ditetapkan eksplisit untuk kompatibilitas MarkerCluster pada peta tanpa tile.

Ekspor CSV menyertakan UTF-8 BOM agar mudah dibaca spreadsheet. Sel teks yang diawali karakter formula diproteksi dengan apostrof; angka latitude negatif tetap numerik. GeoJSON menggunakan Point dengan urutan longitude-latitude dan seluruh properti data yang relevan. Hasil kosong tetap dapat diekspor sebagai header CSV atau FeatureCollection kosong.

### 6.3 Keamanan dasar

Teks pengguna pada popup/tooltip di-escape sebagai HTML. Karakter dolar, backtick, dan backslash juga dinetralkan untuk mencegah interpolasi template literal JavaScript Folium. Tautan arah dibangun hanya dari koordinat numerik, bukan URL yang diunggah. Batas file, baris, dan panjang teks mengurangi penyalahgunaan sumber daya. Tidak ada secrets di kode dan perlindungan CORS/XSRF bawaan tidak dimatikan.

Langkah tersebut merupakan mitigasi dasar, bukan bukti audit keamanan menyeluruh. Deployment publik dengan data riil tetap memerlukan review, pemantauan, serta pembaruan dependensi.

## 7. Instalasi dan operasi lokal

### 7.1 Lingkungan yang diuji

Python 3.11.2 di Linux x86-64; Streamlit 1.51.0, streamlit-folium 0.25.3, Folium 0.20.0, pandas 2.3.3, NumPy 2.2.6, scikit-learn 1.7.2, dan SciPy 1.17.1. Versi ini dipin dalam requirements. Pilih Python 3.11.x yang masih menerima pembaruan keamanan di mesin pengguna.

### 7.2 Perintah utama

macOS/Linux, di folder `nusapeta`:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows, tanpa aktivasi PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Buka http://localhost:8501. Ctrl+C menghentikan server. Gunakan `--server.port 8502` jika port sudah dipakai. Perintah `python -m ...` membantu memastikan pip dan Streamlit memakai interpreter yang sama.

### 7.3 Skenario praktikum

1. Periksa metrik awal 36/24/12/12 dan label data pembelajaran.
2. Pilih Bandung: 3 titik. Klik kampus dan periksa detail.
3. Reset; pilih UGM sebagai acuan dan radius 10 km: 3 titik Sleman.
4. Reset; cari `kopi wifi belajar` dan `batik tulis pewarna alami` di tab ML.
5. Masukkan kueri tidak dikenal, lalu amati abstention.
6. Unggah template dua baris; ekspor hasil; uji file salah dengan latitude 110.

CSV diunggah melalui sidebar, bukan disalin ke server secara manual. Mengganti dataset bawaan secara permanen memerlukan perubahan file repo dan commit. Generator `tools/create_sample_data.py` dapat membuat ulang demo deterministik, tetapi akan menimpa file data contoh—jangan jalankan pada salinan yang telah diisi hasil observasi tanpa backup.

## 8. Pengujian dan hasil

### 8.1 Unit dan integrasi

```bash
python -m pip install -r requirements.txt pytest==8.4.2
python -m pytest -q --junitxml=docs/evidence/junit.xml
python tools/evaluate_ml.py
```

| Kelompok tes | Jumlah | Fokus |
| --- | --- | --- |
| Data | 34 | Skema, input salah, filter, encoding, ekspor. |
| Geospasial | 13 | Jarak, simetri, radius, acuan invalid. |
| Rekomendasi | 18 | Relevansi dasar, rumus, abstain, determinisme. |
| Peta | 9 | Escape, atribusi, maxZoom, fokus, heatmap. |
| Integrasi Streamlit | 7 | Metrik dan perubahan widget tanpa exception. |
| Total | 81 | Seluruhnya lulus pada eksekusi lokal. |

Bukti tersedia dalam `docs/evidence/pytest.txt` dan `junit.xml`. Durasi eksekusi suite tercatat di log; angka tersebut bukan benchmark performa aplikasi. Persentase coverage tidak dilaporkan karena coverage tidak diukur.

### 8.2 Uji browser

Playwright Chromium menjalankan 11 pemeriksaan yang lulus: muat Leaflet, filter kota, klik marker/popup, kueri relevan, kueri tak dikenal, unduh CSV/GeoJSON, unggah valid, penetralan teks berbahaya, penolakan koordinat invalid, pemulihan ke data contoh, dan layout mobile 390×844 dengan sidebar yang dapat ditutup sepenuhnya. Tidak ada page-level JavaScript error yang tercatat.

Pengujian browser memakai Kontur lokal, bukan scraping tile OSM. Sandbox membutuhkan flag pengujian untuk mengabaikan error sertifikat proxy; flag itu hanya pada konteks browser uji, bukan konfigurasi aplikasi. Perincian ada di `PENGUJIAN.md` dan `browser_smoke.json`. AppTest sendiri tidak merender Leaflet, sehingga tes browser menambah bukti yang tidak tercakup tes Python.

### 8.3 Evaluasi rekomendasi

Enam kueri berlabel relevansi buatan penyusun menghasilkan Hit@3 = 1,000 dan MRR@3 = 1,000. Hit@3 mengukur proporsi kueri dengan hasil relevan dalam tiga teratas; MRR@3 memakai kebalikan peringkat hasil relevan pertama. Semua enam kasus memiliki hasil relevan pertama di peringkat satu.

**Keterbatasan:** kueri dipilih berdasarkan data sintetis yang sama dan tidak mempunyai holdout independen. Hasil tidak boleh ditulis sebagai “akurasi AI 100%”, tidak mengukur semua hasil, dan tidak membuktikan kepuasan pengguna. Evaluasi lanjutan memerlukan kueri alami baru, label oleh beberapa penilai, pembanding baseline, dan pemisahan tuning/uji.

### 8.4 Temuan dan batas pengujian

Selama pengujian ditemukan kebutuhan maxZoom eksplisit untuk peta tanpa tile, tumpang tindih dua cluster jenis, serta perlunya escape template JS di samping HTML. Ketiganya diperbaiki dan diuji. Lebar sidebar juga dikembalikan ke perilaku asli Streamlit agar tertutup sepenuhnya pada mobile. Urutan DOM marker juga tidak boleh diasumsikan tetap oleh skrip browser.

Belum dilakukan: deployment pada akun pengguna, uji lapangan, beban banyak pengguna, benchmark semua ukuran dataset, audit keamanan penuh, semua browser, atau pengujian routing eksternal. Status ini dilaporkan secara terbuka agar hasil proyek tidak melebihi bukti.

## 9. Deployment online

Panduan mengikuti dokumentasi resmi Streamlit [R1–R2]. Langkah ringkas:

1. Jalankan tes lokal dan pastikan semua folder proyek lengkap.
2. Unggah isi folder `nusapeta` ke root repositori GitHub; entrypoint `app.py`.
3. Buka share.streamlit.io, pilih Create app, repository, branch `main`, dan file `app.py`.
4. Advanced settings: pilih Python 3.11, sama mayor/minor dengan lingkungan uji. Tidak ada secrets yang dibutuhkan.
5. Deploy, baca log, lalu uji URL yang diberikan pada jendela privat dan ponsel.
6. Catat URL, tanggal, browser, hasil uji, dan screenshot yang benar-benar diperoleh.

Dependensi runtime ada pada `requirements.txt`. Tidak ada kebutuhan `packages.txt` untuk runtime. Jangan mengunggah venv, token, `.env`, data pribadi, atau secrets. Jika memakai layout subfolder, sesuaikan entrypoint dan pastikan konfigurasi `.streamlit` berada pada lokasi kerja yang benar; layout root direkomendasikan.

Deployment **belum dilakukan pada akun pengguna** dalam paket ini. Tidak ada URL produksi yang diklaim. Cloud memerlukan akun/otorisasi pengguna. Checklist lengkap dan troubleshooting tersedia di `docs/DEPLOYMENT.md`. Jangan mengandalkan `runtime.txt`; pilih versi Python melalui Advanced settings.

### Kriteria penerimaan setelah deploy

- Halaman dapat dibuka tanpa traceback dan menampilkan data demo berlabel.
- Filter Bandung, radius UGM, rekomendasi batik, dan kueri tidak dikenal bekerja.
- Template valid diterima; koordinat invalid ditolak; unduhan dapat dibaca.
- Interaksi ponsel dapat dilakukan; atribusi tetap terlihat.
- Peta OSM diuji manual dengan koneksi yang sesuai; jika provider diblokir, keterbatasan dijelaskan.
- Tidak ada kredensial atau data pribadi pada repository publik.

## 10. Pembahasan dan kesimpulan

NusaPeta memenuhi tujuan prototipe pembelajaran: kode dapat dijalankan, data demo tersedia, interaksi peta dan rekomendasi terintegrasi, serta perilaku penting memiliki bukti tes. Pemilihan algoritme sederhana memudahkan penelusuran skor dan menghindari ketergantungan layanan AI berbayar.

Kualitas rekomendasi sangat bergantung pada kualitas deskripsi. TF-IDF dapat gagal pada sinonim, typo, atau kebutuhan implisit. Koordinat contoh serta heatmap tidak boleh ditafsirkan sebagai bukti potensi ekonomi. Kontur lokal mengurangi ketergantungan tile, tetapi aset CDN membuat aplikasi tidak dijamin offline penuh. Batas 2.000 baris adalah pagar praktikum, bukan jaminan skala produksi.

Prioritas pengembangan: data berizin dan terverifikasi, evaluasi kueri independen, pengayaan sinonim, validasi poligon wilayah, serta basis data dan autentikasi bila benar-benar diperlukan. Fitur tambahan sebaiknya disertai tes dan alasan kebutuhan, bukan sekadar menambah kompleksitas.

## 11. Dokumentasi antarmuka

![Tampilan peta NusaPeta](evidence/tampilan_peta.png)

Gambar 2. Tangkapan layar aplikasi yang dijalankan: peta nasional, cluster gabungan, filter, metrik, dan panel detail. Ini bukan mockup. Seluruh titik usaha adalah contoh sintetis.

<!-- pagebreak -->

![Tampilan rekomendasi NusaPeta](evidence/tampilan_rekomendasi.png)

Gambar 3. Rekomendasi pada kueri kopi, menampilkan skor gabungan, kata yang cocok, dan jarak garis lurus. Nilai skor bukan probabilitas atau rating usaha.

<!-- pagebreak -->

## 12. Lampiran pengumpulan proyek

### 12.1 Berkas yang diserahkan

| Kelompok | Berkas utama | Fungsi |
| --- | --- | --- |
| Aplikasi | app.py, core/, assets/ | Kode lengkap, UI, peta, dan ML. |
| Data | lokasi.csv, template, evaluation_queries.json | Demo, input pengguna, sanity check. |
| Reproduksi | requirements, tests/, tools/ | Instalasi, uji, evaluasi, pembuat dokumen. |
| Laporan | LAPORAN_PROYEK.md/.docx/.pdf | Sumber editable, dokumen modern, dan versi baca. |
| Operasional | README, DEPLOYMENT, PENGUJIAN, KAMUS_DATA | Panduan praktikum dan deployment. |
| Presentasi | VIDEO_PRESENTASI.md/.docx/.pdf | Rundown 8 menit dan poin narasi; bukan video jadi. |
| Bukti | docs/evidence/ | Log, hasil JSON/XML, lingkungan, dan screenshot nyata. |

Kode penuh terdapat pada paket proyek dan tidak digantikan oleh pseudocode laporan. Gunakan `python tools/build_documents.py` untuk membuat ulang DOCX/PDF dari Markdown. Perubahan langsung di DOCX tidak otomatis kembali ke Markdown.

### 12.2 Format video

Rundown delapan menit mencakup pembuka (35 detik), tujuan (35), data (40), demo peta (80), ML (70), arsitektur (50), pengujian (70), deployment (60), dan penutup (40). Format 16:9, MP4 H.264, 1080p, 30 fps disarankan. Rekam interaksi asli, tampilkan hasil tes aktual, dan jangan menyatakan sudah online sebelum deployment berhasil. Detail shot list, narasi, serta checklist terdapat pada dokumen video terpisah.

### 12.3 Checklist integritas akademik

- Isi identitas dan pembagian tugas sesuai pekerjaan sebenarnya.
- Cantumkan bantuan alat/perangkat lunak sesuai kebijakan kampus.
- Pertahankan label data demo dan jangan mengarang hasil survei/responden.
- Tambahkan hasil pengujian sendiri jika melakukan perubahan kode/data.
- Isi URL repo/Cloud hanya setelah benar-benar dibuat dan diuji.
- Patuhi izin data, lisensi pustaka, dan atribusi peta.

<!-- pagebreak -->

## Referensi

Dokumentasi daring diperiksa pada 30 November 2026. Perubahan layanan/versi di masa mendatang perlu diperiksa ulang.

- [R1] Streamlit. Deploy your app on Community Cloud. https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- [R2] Streamlit. App dependencies. https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- [R3] scikit-learn. TfidfVectorizer. https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html
- [R4] Folium. Dokumentasi. https://python-visualization.github.io/folium/latest/
- [R5] Natural Earth. Terms of Use. https://www.naturalearthdata.com/about/terms-of-use/
- [R6] OpenStreetMap Foundation. Tile Usage Policy. https://operations.osmfoundation.org/policies/tiles/

Lisensi proyek MIT, data sintetis CC0, dan kontur Natural Earth domain publik. Font dan pustaka pihak ketiga mempertahankan lisensi masing-masing; lihat `THIRD_PARTY_NOTICES.md`.
