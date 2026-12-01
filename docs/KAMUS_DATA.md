# Kamus Data NusaPeta

Versi 1.0 · CSV UTF-8/UTF-8 BOM · delimiter koma · WGS84 / EPSG:4326.

## Kolom input

| Kolom | Tipe / wajib | Aturan dan contoh |
| --- | --- | --- |
| id | Teks, wajib | Unik; 1–40 karakter huruf/angka/`_`/`-`. Contoh `U-BDG-01`. |
| nama | Teks, wajib | Maks. 150 karakter. Contoh `Kopi Ruang Tumbuh (Demo)`. |
| jenis | Enum, wajib | Tepat `UMKM` atau `Kampus`, peka kapitalisasi. |
| kategori | Teks, wajib | Maks. 80 karakter. Contoh `Kuliner`, `Kerajinan`, `Pendidikan`. |
| kota | Teks, wajib | Maks. 100 karakter. Kota/kawasan referensi, bukan join batas administrasi resmi. |
| provinsi | Teks, wajib | Maks. 100 karakter. Label referensi; tidak diverifikasi otomatis terhadap koordinat. |
| latitude | Angka, wajib | −11,5…6,5; gunakan titik desimal pada CSV. |
| longitude | Angka, wajib | 94…141,5; gunakan titik desimal pada CSV. |
| deskripsi | Teks, wajib | Maks. 800 karakter. Ringkas, relevan untuk pencarian; jangan memuat data pribadi. |
| status_data | Enum, wajib | `Contoh sintetis`, `Referensi kampus`, atau `Data pengguna`. |
| sumber | Teks, wajib | Maks. 350 karakter. Asal/tanggal/izin data; bukan bukti verifikasi otomatis. |
| alamat | Teks, opsional | Maks. 250 karakter. Dikosongkan bila tidak diperlukan. |
| kata_kunci | Teks, opsional | Maks. 300 karakter; kata dipisahkan spasi, untuk meningkatkan pencarian. |

Kolom wajib tidak boleh kosong. Nilai angka NaN/infinity ditolak. Dataset kosong, lebih dari 2.000 baris, ukuran lebih dari 2 MiB, kolom duplikat, dan ID duplikat juga ditolak. Kolom tambahan diabaikan dengan peringatan. Beberapa usaha pada satu gedung boleh memiliki koordinat sama; sistem hanya memberi peringatan.

Pagar koordinat berbentuk kotak yang mencakup Indonesia dan sebagian wilayah di sekitarnya. Ia **bukan** pemeriksaan batas negara, kota, atau provinsi. Nama administratif yang salah eja masih mungkin lolos. Untuk data riil, tambahkan validasi poligon dan kamus wilayah yang sah bila dibutuhkan.

## Kolom hasil perhitungan

| Kolom | Arti | Catatan |
| --- | --- | --- |
| jarak_km | Jarak great-circle dari acuan | Haversine pada model bumi bola. Bukan jarak jalan. |
| skor_teks | Cosine similarity TF-IDF | 0–1; kandidat nol dibuang dari rekomendasi. |
| skor_jarak | `1 / (1 + jarak_km / 5)` | 0–1, mendekati 1 untuk titik sangat dekat. |
| skor_total | Gabungan bobot teks dan jarak | Untuk pemeringkatan, bukan probabilitas atau rating. |
| kata_cocok | Hingga 3 fitur dengan kontribusi terbesar | Dapat berupa kata tunggal atau pasangan kata. |

Mengunggah ulang CSV hasil ekspor diperbolehkan. Kolom hasil perhitungan akan diabaikan dan dihitung ulang terhadap acuan saat ini. Perlindungan formula spreadsheet menambahkan apostrof pada teks yang diawali simbol formula; apostrof ini akan tetap menjadi bagian teks saat diimpor kembali.

## GeoJSON

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [107.6197, -6.8845]
      },
      "properties": {
        "id": "U-BDG-01",
        "nama": "Kopi Ruang Tumbuh (Demo)",
        "status_data": "Contoh sintetis"
      }
    }
  ]
}
```

Ini cuplikan struktur, bukan salinan semua properti yang diekspor. Urutan GeoJSON **longitude dahulu**, berbeda dari pasangan `latitude, longitude` pada Folium dan Haversine. Ekspor kosong menghasilkan FeatureCollection dengan `features: []`, bukan error.

## Provenance & perizinan

UMKM demo seluruhnya sintetis, sedangkan kampus hanya referensi nama dengan titik perkiraan. Tidak ada rating, jam buka, biaya, atau jumlah pengunjung karena informasi tersebut tidak dikumpulkan. Lihat `data/README.md` untuk sumber kontur dan aturan penggantian data.

Untuk observasi mahasiswa, minta persetujuan publikasi lokasi usaha, catat tanggal dan sumber, minimalkan atribut, dan hindari alamat rumah/kontak pribadi. `Data pengguna` berarti asal input pengguna, **bukan** klaim bahwa isinya telah diverifikasi.
