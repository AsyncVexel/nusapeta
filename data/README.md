# Data pembelajaran NusaPeta

- `lokasi.csv`: 36 titik di 12 kota/kawasan; 24 UMKM **fiktif** dan 12 kampus referensi.
- `template_lokasi.csv`: dua baris contoh untuk menguji unggahan. Ganti dengan hasil observasi yang diizinkan.
- `evaluation_queries.json`: enam kueri dan daftar ID relevan buatan penyusun untuk sanity check rekomendasi. Bukan benchmark independen.
- `basemap.geojson`: subset kontur Natural Earth 1:110m, domain publik. Tidak memuat semua pulau kecil dan bukan batas administratif presisi.

## Provenance

Nama UMKM, kategori, deskripsi, dan posisi UMKM seluruhnya disusun secara sintetis pada 30 November 2026. Kesamaan nama dengan usaha nyata tidak disengaja. Semua nama UMKM diakhiri `(Demo)`. Titik UMKM digeser secara deterministik dari titik perkiraan kampus; bukan lokasi usaha yang disurvei.

Nama kampus mengacu pada institusi nyata. URL situs institusi tersedia pada kolom `sumber` **hanya sebagai referensi nama**. Koordinat dibulatkan/perkiraan kawasan, bukan gerbang atau gedung resmi. Kata kunci program/riset merupakan skenario pencarian, bukan pernyataan tentang program resmi kampus. Tidak ada klaim bahwa data telah diverifikasi institusi atau lapangan. `Sleman` mencakup kawasan UGM di DI Yogyakarta; label kota/kawasan tidak digunakan untuk analisis batas administrasi.

Kontur: https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson

Lisensi Natural Earth: https://www.naturalearthdata.com/about/terms-of-use/

Data lokasi demo dan kueri evaluasi disediakan dengan CC0-1.0. Lisensi kode di `LICENSE`. Nama institusi tidak menyiratkan afiliasi/dukungan. Hak penggunaan data yang diunggah menjadi tanggung jawab pengunggah.

## Sebelum memakai data riil

1. Minta izin pemilik UMKM untuk publikasi posisi bisnis, nama, kategori, dan sumber.
2. Jangan unggah nomor pribadi, alamat rumah, identitas mahasiswa, atau data sensitif.
3. Catat koordinat WGS84 dari observasi yang sah; verifikasi latitude dan longitude tidak tertukar.
4. Gunakan `status_data=Data pengguna`, isi `sumber` dengan asal/tanggal/izin yang ringkas, tanpa data pribadi.
5. Kotak koordinat Indonesia dalam validator hanya pemeriksaan kewajaran. Ia tidak membuktikan titik berada di wilayah Indonesia.
6. Aplikasi tidak mendukung penyimpanan permanen unggahan. Untuk mengganti data demo secara permanen, edit CSV di repositori lalu commit; untuk produksi gunakan basis data dengan kontrol akses.
