# Kredit dan lisensi pihak ketiga

## Data dan tampilan

- Kode, dokumen proyek, CSS, kompas SVG, dan diagram asli NusaPeta: lisensi MIT di `LICENSE`.
- Data UMKM sintetis, titik referensi yang disusun untuk demo, serta kueri evaluasi: CC0-1.0. Nama institusi tidak menyiratkan dukungan/afiliasi.
- `data/basemap.geojson`: subset Natural Earth Admin 0 Countries 1:110m, domain publik. Sumber: https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson. Ketentuan: https://www.naturalearthdata.com/about/terms-of-use/. Diunduh 30 November 2026; disederhanakan propertinya, bukan digeneralisasi lagi geometrinya.
- Mode peta jalan: © OpenStreetMap contributors, https://www.openstreetmap.org/copyright. Data/tile OSM **tidak disertakan** dalam ZIP. Kebijakan tile: https://operations.osmfoundation.org/policies/tiles/.
- Font DejaVu untuk generator PDF disertakan dalam `assets/fonts`. Lisensi lengkap tersedia di `assets/fonts/LICENSE-DejaVu.txt`.

## Pustaka

Streamlit, streamlit-folium, Folium, Leaflet, pandas, NumPy, scikit-learn, SciPy, pytest, Playwright, python-docx, dan ReportLab mempertahankan lisensi masing-masing. Distribusi Python dipasang dari package index lewat requirements; kode pustaka tidak disalin ke repositori proyek. Komponen Folium dapat memuat aset JavaScript/CSS pihak ketiga dari CDN; ini salah satu alasan aplikasi tidak dijanjikan offline penuh.

Google Maps hanya berupa tautan keluar untuk permintaan arah dengan koordinat tujuan. Tidak ada integrasi API Google, API key, atau klaim lisensi layanan tersebut sebagai bagian proyek.
