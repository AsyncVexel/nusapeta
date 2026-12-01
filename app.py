"""NusaPeta — peta UMKM & kampus Indonesia untuk praktikum mahasiswa.
Jalankan: python -m streamlit run app.py
"""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

import streamlit as st
from streamlit_folium import st_folium

from core.data import ALL_COLUMNS, DataValidationError, filter_locations, load_locations, to_geojson, to_safe_csv
from core.geo import with_distances, within_radius
from core.maps import build_map, directions_url
from core.recommender import ContentRecommender

ROOT = Path(__file__).resolve().parent
st.set_page_config(
    page_title="NusaPeta · Temukan potensi lokal", page_icon="🧭",
    layout="wide", initial_sidebar_state="expanded",
)
st.html(f"<style>{(ROOT / 'assets/style.css').read_text(encoding='utf-8')}</style>")


@st.cache_data(show_spinner=False)
def load_demo(modified_time: float):
    # modified_time membuat cache diperbarui jika file demo diganti.
    return load_locations(ROOT / "data/lokasi.csv")


def html(text: str) -> str:
    return escape(str(text), quote=True)


def reset_filters(suffix: str):
    for prefix, value in {
        "search": "", "city": "Semua kota", "types": ["UMKM", "Kampus"],
        "category": "Semua kategori", "limit_radius": False,
    }.items():
        st.session_state[f"{prefix}_{suffix}"] = value
    st.session_state["map_focus"] = False


# ---------- Data dan kontrol sidebar ----------
with st.sidebar:
    st.html('<div class="brand"><div class="brand-symbol">⌁</div><div class="brand-name">nusapeta<span>.</span></div></div><div class="brand-sub">PETA POTENSI INDONESIA</div>')
    st.html('<div class="sidebar-eyebrow">SUMBER PENJELAJAHAN</div>')
    source = st.radio("Sumber data", ["Data contoh", "Unggah CSV"], horizontal=True, label_visibility="collapsed", key="source_mode")
    if source == "Unggah CSV":
        upload = st.file_uploader("CSV UTF-8 · maksimum 2 MiB", type=["csv"], key="csv_upload")
        st.caption("Data menggantikan contoh untuk sesi ini; tidak disimpan permanen oleh aplikasi.")
        st.download_button("Unduh template CSV", (ROOT / "data/template_lokasi.csv").read_bytes(), "template_lokasi.csv", "text/csv", key="template_sidebar", width="stretch")
        if upload is None:
            st.info("Unggah CSV atau pilih Data contoh untuk mulai.")
            st.stop()
        try:
            dataset = load_locations(upload.getvalue())
        except DataValidationError as exc:
            st.error(str(exc))
            st.stop()
    else:
        dataset = load_demo((ROOT / "data/lokasi.csv").stat().st_mtime)
    data = dataset.data
    for warning in dataset.warnings:
        st.warning(warning)
    signature = sha256(data.to_csv(index=False).encode()).hexdigest()
    suffix = signature[:10]
    st.html('<div class="sidebar-eyebrow">SESUAIKAN PENCARIAN</div>')
    search = st.text_input("Cari lokasi", placeholder="Nama, kota, atau kategori…", key=f"search_{suffix}", max_chars=150)
    city = st.selectbox("Kota / kawasan", ["Semua kota"] + sorted(data["kota"].unique()), key=f"city_{suffix}")
    kinds = st.multiselect("Jenis lokasi", ["UMKM", "Kampus"], default=["UMKM", "Kampus"], key=f"types_{suffix}")
    category = st.selectbox("Kategori", ["Semua kategori"] + sorted(data["kategori"].unique()), key=f"category_{suffix}")
    campuses = data.loc[data["jenis"].eq("Kampus")]
    campus_lookup = campuses.set_index("id")["nama"].to_dict()
    with st.expander("Titik acuan & radius", expanded=False):
        st.caption("Acuan untuk jarak dan rekomendasi. Bukan GPS pengguna.")
        origin_modes = ["Pilih kampus", "Koordinat manual"] if len(campuses) else ["Koordinat manual"]
        mode = st.radio("Sumber titik acuan", origin_modes, key=f"origin_mode_{suffix}")
        if mode == "Pilih kampus":
            campus_ids = campuses["id"].tolist()
            campus_index = campus_ids.index("K-YGY-01") if "K-YGY-01" in campus_ids else 0
            origin_id = st.selectbox("Kampus acuan", campus_ids, index=campus_index, format_func=campus_lookup.get, key=f"origin_campus_{suffix}")
            point = campuses.loc[campuses["id"].eq(origin_id)].iloc[0]
            origin = (float(point["latitude"]), float(point["longitude"]))
            origin_label = str(point["nama"])
        else:
            lat = st.number_input("Latitude acuan", -11.5, 6.5, -7.7714, step=0.0001, format="%.5f", key=f"lat_{suffix}")
            lon = st.number_input("Longitude acuan", 94.0, 141.5, 110.3775, step=0.0001, format="%.5f", key=f"lon_{suffix}")
            origin = (lat, lon)
            origin_label = "Koordinat manual"
        limit_radius = st.toggle("Batasi radius", value=False, key=f"limit_radius_{suffix}")
        radius_km = st.slider("Radius (km)", 1, 100, 10, key=f"radius_{suffix}", disabled=not limit_radius)
        st.caption("Jarak garis lurus Haversine, bukan rute kendaraan.")
    st.button("Atur ulang filter", on_click=reset_filters, args=(suffix,), width="stretch")
    st.html('<div class="sidebar-footer"><strong>Ruang belajar, bukan direktori resmi.</strong><br>Data demo diberi label. Verifikasi lokasi sebelum kunjungan atau publikasi.</div>')
    st.caption("NusaPeta / Student project kit / v1.0")

filtered = filter_locations(
    data, search=search, city=None if city == "Semua kota" else city,
    types=kinds, category=None if category == "Semua kategori" else category,
)
filtered = with_distances(filtered, origin)
if limit_radius:
    filtered = within_radius(filtered, radius_km)

# Indeks hanya disimpan di session_state pengguna, bukan cache bersama untuk unggahan.
if st.session_state.get("model_signature") != signature:
    st.session_state["content_model"] = ContentRecommender.fit(data)
    st.session_state["model_signature"] = signature
model = st.session_state["content_model"]

# ---------- Identitas halaman ----------
source_label = "DATA PEMBELAJARAN" if source == "Data contoh" else "DATA UNGGAHAN · BELUM DIVERIFIKASI"
st.html(f'<div class="topline"><div class="eyebrow">INDONESIA / ATLAS POTENSI LOKAL</div><span class="chip">● {source_label}</span></div>')
compass = b64encode((ROOT / "assets/compass.svg").read_bytes()).decode()
st.html(f'''<div class="hero"><div><h1>Potensi lokal,<br><em>dalam satu peta.</em></h1><p>Jelajahi UMKM dan kampus. Temukan ruang untuk belajar,<br>berkolaborasi, dan tumbuh bersama.</p></div>
<div class="hero-art"><img src="data:image/svg+xml;base64,{compass}" width="155" height="145" alt="Ilustrasi kompas"/></div></div>''')

stat_cols = st.columns(4)
for col, label, value in zip(stat_cols, ["Titik ditampilkan", "UMKM lokal", "Kampus referensi", "Kota / kawasan"], [len(filtered), int(filtered["jenis"].eq("UMKM").sum()), int(filtered["jenis"].eq("Kampus").sum()), filtered["kota"].nunique()]):
    col.metric(label, value)
st.caption(f"Ringkasan mengikuti filter • {len(data)} titik pada dataset aktif • titik acuan: {origin_label}.")

tab_map, tab_ml, tab_data, tab_about = st.tabs(["Jelajah peta", "Rekomendasi ML", "Data & ekspor", "Tentang proyek"])

# ---------- Jelajah peta ----------
with tab_map:
    left, right = st.columns([2.2, 1], gap="large")
    selected_id = None
    if not filtered.empty:
        options = filtered["id"].tolist()
        select_key = f"detail_{suffix}"
        pending = st.session_state.pop("pending_marker", None)
        if pending in options:
            st.session_state[select_key] = pending
        if st.session_state.get(select_key) not in options:
            st.session_state[select_key] = "U-BDG-01" if "U-BDG-01" in options else options[0]
        names = filtered.set_index("id")["nama"].to_dict()
        with right:
            st.html('<div class="section-label">02 / LEBIH DEKAT</div><div class="section-title">Cerita di balik titik</div>')
            selected_id = st.selectbox("Lokasi terpilih", options, format_func=names.get, key=select_key, label_visibility="collapsed")
            row = filtered.loc[filtered["id"].eq(selected_id)].iloc[0]
            with st.container(border=True):
                st.html(f'''<div class="detail-type">{html(row['jenis']).upper()} / {html(row['kategori']).upper()}</div>
                <div class="detail-title">{html(row['nama'])}</div><div class="detail-city">{html(row['kota'])} · {html(row['provinsi'])}</div>
                <div class="detail-description">{html(row['deskripsi'])}</div>
                <span class="data-status">{html(row['status_data'])}</span>
                <div class="detail-stat"><span>Jarak dari acuan</span><strong>{row['jarak_km']:,.2f} km</strong></div>
                <div class="detail-stat"><span>Koordinat</span><strong>{row['latitude']:.4f}, {row['longitude']:.4f}</strong></div>''')
                st.link_button("Buka arah di Google Maps ↗", directions_url(row["latitude"], row["longitude"]), width="stretch", type="primary")
                st.caption("Layanan eksternal. Titik contoh bukan petunjuk kunjungan; jarak di atas bukan jarak jalan.")
            with st.expander("Asal data & catatan"):
                st.write(str(row["sumber"]))
                st.caption(str(row["alamat"]))
    else:
        with right:
            st.info("Tidak ada lokasi yang cocok. Ubah filter, tambah radius, atau klik Atur ulang filter.")
    with left:
        title_col, style_col = st.columns([1.5, 1])
        with title_col:
            st.html('<div class="section-label">01 / JELAJAH NUSANTARA</div><div class="section-title">Peta persebaran</div>')
        with style_col:
            map_style = st.selectbox("Gaya peta", ["Kontur lokal", "OpenStreetMap"], label_visibility="collapsed", key="map_style")
        st.html('<div class="map-key"><span><i class="dot"></i>UMKM</span><span><i class="dot orange"></i>Kampus</span><span>Angka pada marker = jumlah titik</span></div>')
        toggle_a, toggle_b = st.columns(2)
        heat = toggle_a.toggle("Heatmap titik", value=False, key="map_heat")
        focus = toggle_b.toggle("Fokus lokasi terpilih", value=False, key="map_focus", disabled=filtered.empty)
        map_obj = build_map(
            filtered, selected_id=selected_id, basemap=map_style, heatmap=heat,
            origin=origin if limit_radius else None,
            radius_km=radius_km if limit_radius else None, focus=focus,
        )
        map_state = "|".join([signature, ",".join(filtered["id"]), str(selected_id), map_style, str(heat), str(focus), str(origin), str(radius_km if limit_radius else None)])
        response = st_folium(
            map_obj, height=440, use_container_width=True,
            returned_objects=["last_object_clicked_tooltip"],
            key="map_" + sha256(map_state.encode()).hexdigest()[:14],
        )
        clicked_tooltip = response.get("last_object_clicked_tooltip") if response else None
        if isinstance(clicked_tooltip, str):
            clicked_id = clicked_tooltip.split(" · ", 1)[0].strip()
            if clicked_id in set(filtered["id"]) and clicked_id != selected_id:
                st.session_state["pending_marker"] = clicked_id
                st.rerun()
        st.caption("Klik marker untuk detail • gulir untuk zoom • geser untuk jelajah. Heatmap = kepadatan data yang tampil, bukan potensi ekonomi.")
        if map_style == "Kontur lokal":
            st.caption("Kontur Natural Earth 1:110m disertakan lokal; pulau kecil dapat tidak terlihat. Pilih OpenStreetMap untuk detail jalan (perlu internet).")
        else:
            st.caption("© OpenStreetMap contributors. Tile dimuat oleh browser; tidak ada unduhan massal. Peta jalan memerlukan koneksi internet.")
    st.html('<div class="hint-box"><strong>Mulai dari satu kebutuhan.</strong> Coba tab Rekomendasi ML dengan “kopi wifi untuk belajar”, atau pilih satu kota untuk melihat potensi di sekitarnya.</div>')

# ---------- Rekomendasi machine learning ----------
with tab_ml:
    st.html('<div class="section-label">03 / TEMUKAN KECOCOKAN</div><div class="section-title">Kebutuhanmu, titik awalnya.</div>')
    st.write("Rekomendasi berbasis konten: kemiripan kata dan kedekatan dengan titik acuan. Tidak memakai API berbayar.")
    query = st.text_input("Apa yang Anda cari?", value="kopi wifi untuk belajar", max_chars=240, key="ml_query", placeholder="Misalnya: batik tulis pewarna alami")
    config1, config2 = st.columns([2, 1])
    weight = config1.slider("Bobot kemiripan teks", 0.0, 1.0, 0.75, 0.05, key="ml_weight", help="Sisa bobot digunakan untuk kedekatan. Kecocokan kata tetap diwajibkan, bahkan jika bobot teks nol.")
    top_k = config2.slider("Jumlah rekomendasi", 1, 6, 3, key="ml_top_k")
    st.caption(f"Kandidat mengikuti semua filter sidebar: {len(filtered)} titik. Acuan jarak: {origin_label}. Indeks TF-IDF dipelajari dari seluruh dataset aktif.")
    recommendations = model.recommend(query, origin, filtered["id"].tolist(), text_weight=weight, top_k=top_k)
    if recommendations.empty:
        st.info("Belum ada kecocokan kata pada hasil filter. Isi kueri, gunakan kata yang ada pada deskripsi data, atau longgarkan filter. Model tidak membuat hasil acak.")
    else:
        for start in range(0, len(recommendations), 3):
            columns = st.columns(min(3, len(recommendations) - start))
            for offset, col in enumerate(columns):
                rank = start + offset
                rec = recommendations.iloc[rank]
                with col, st.container(border=True):
                    st.html(f'''<div class="rank-number">REKOMENDASI / {rank+1:02}</div><div class="rank-title">{html(rec['nama'])}</div>
                    <div class="rank-sub">{html(rec['kategori'])} · {html(rec['kota'])}</div><div class="rank-copy">{html(rec['deskripsi'])}</div>
                    <div class="rank-score">{rec['skor_total']:.3f}</div><div class="rank-label">SKOR GABUNGAN / BUKAN PROBABILITAS</div>''')
                    st.progress(float(rec["skor_total"]))
                    st.caption(f"Kata cocok: {rec['kata_cocok']}\n\nJarak garis lurus: {rec['jarak_km']:.2f} km")
                    st.link_button("Lihat arah ↗", directions_url(rec["latitude"], rec["longitude"]), width="stretch")
        st.download_button("Unduh hasil rekomendasi", to_safe_csv(recommendations), "rekomendasi_nusapeta.csv", "text/csv", key="ml_csv")
    with st.expander("Bagaimana model menghitung skor?"):
        st.markdown("""
1. Gabungkan nama, jenis, kategori, kota, provinsi, deskripsi, dan kata kunci.
2. `TfidfVectorizer` mempelajari kosakata serta bobot IDF dari **dataset aktif**, dengan unigram + bigram dan stopword sederhana bahasa Indonesia.
3. Transformasikan kueri; hitung cosine similarity terhadap setiap titik.
4. Hitung kedekatan menggunakan jarak Haversine. Saring sesuai sidebar dan abaikan titik dengan kemiripan teks nol.
5. Urutkan skor gabungan; jika seri, dahulukan jarak lebih dekat lalu ID.
""")
        st.code("kedekatan = 1 / (1 + jarak_km / 5)\nskor = bobot_teks * cosine + (1 - bobot_teks) * kedekatan", language="python")
        st.warning("Ini baseline information retrieval / ML berbasis konten, bukan LLM dan bukan pemahaman makna mendalam. Skor bukan probabilitas, rating usaha, atau akurasi model. Sinonim yang tidak ada di data dapat gagal ditemukan.")
        if not recommendations.empty:
            st.dataframe(recommendations[["nama", "skor_teks", "skor_jarak", "skor_total", "jarak_km", "kata_cocok"]], hide_index=True, width="stretch")

# ---------- Data dan ekspor ----------
with tab_data:
    st.html('<div class="section-label">04 / TRANSPARANSI DATA</div><div class="section-title">Baca, periksa, dan gunakan kembali.</div>')
    st.info("Dataset bawaan berisi 24 UMKM fiktif dan 12 kampus nyata dengan titik perkiraan. Unggahan pengguna belum diverifikasi. Jangan gunakan untuk keputusan penting tanpa validasi lapangan.")
    st.dataframe(
        filtered[["id", "nama", "jenis", "kategori", "kota", "provinsi", "latitude", "longitude", "jarak_km", "status_data", "deskripsi", "sumber"]],
        hide_index=True, width="stretch", height=380,
        column_config={"latitude": st.column_config.NumberColumn(format="%.5f"), "longitude": st.column_config.NumberColumn(format="%.5f"), "jarak_km": st.column_config.NumberColumn("Jarak (km)", format="%.2f")},
    )
    d1, d2, d3 = st.columns(3)
    d1.download_button("↓ CSV hasil filter", to_safe_csv(filtered), "lokasi_hasil_filter.csv", "text/csv", width="stretch", key="filtered_csv")
    d2.download_button("↓ GeoJSON hasil filter", to_geojson(filtered), "lokasi_hasil_filter.geojson", "application/geo+json", width="stretch", key="filtered_geojson")
    d3.download_button("↓ Template unggahan", (ROOT / "data/template_lokasi.csv").read_bytes(), "template_lokasi.csv", "text/csv", width="stretch", key="template_main")
    st.caption("GeoJSON memakai urutan [longitude, latitude]. Unduhan hanya data titik, bukan tile peta. CSV melindungi sel teks yang berpotensi menjadi formula spreadsheet.")
    charts1, charts2 = st.columns(2)
    if not filtered.empty:
        with charts1:
            st.subheader("Jenis kegiatan")
            st.bar_chart(filtered["kategori"].value_counts().rename("Jumlah titik"), color="#70916A", horizontal=True)
        with charts2:
            st.subheader("Sebaran kota / kawasan")
            st.bar_chart(filtered["kota"].value_counts().rename("Jumlah titik"), color="#C58B59", horizontal=True)
    with st.expander("Format CSV & aturan validasi"):
        st.code(",".join(ALL_COLUMNS), language=None)
        st.markdown("""
- CSV UTF-8/UTF-8 BOM, pemisah koma; titik untuk desimal. Maksimum **2 MiB / 2.000 baris**.
- Semua kolom di atas wajib kecuali `alamat` dan `kata_kunci`; kolom tambahan diabaikan dengan peringatan.
- `id` unik; hanya huruf, angka, `_`, `-`. `jenis`: `UMKM` atau `Kampus`.
- `status_data`: `Contoh sintetis`, `Referensi kampus`, atau `Data pengguna`.
- Latitude −11,5…6,5; longitude 94…141,5. Ini kotak kewajaran, **bukan validasi batas wilayah**.
- Nilai kosong wajib, duplikat ID, koordinat tidak hingga, serta format salah ditolak. Tidak ada baris yang dibuang diam-diam.
- Unggahan mengganti dataset sesi, bukan menambah data publik. Jangan mengunggah alamat rumah, kontak pribadi, atau data tanpa izin.
""")

# ---------- Tentang ----------
with tab_about:
    st.html('<div class="section-label">05 / DI BALIK PETA</div><div class="section-title">Dibangun untuk dipelajari.</div>')
    st.markdown("""
**NusaPeta** adalah proyek Python yang menghubungkan visualisasi geospasial dengan rekomendasi berbasis konten. Cocok untuk praktikum sistem informasi geografis, data science, dan rekayasa perangkat lunak.

**Alur sistem:** CSV → validasi → filter + Haversine → peta Folium / indeks TF-IDF → detail, rekomendasi, dan ekspor.

**Teknologi:** Streamlit, Folium/Leaflet, pandas, NumPy, dan scikit-learn. Tidak membutuhkan kunci API, GPU, akun peta, atau LLM.

**Cara mencoba dalam tiga menit**
1. Pilih kota Bandung; klik marker atau pilih lokasi di panel detail.
2. Buka Rekomendasi ML, ketik `kopi wifi belajar`, lalu ubah bobot teks.
3. Unduh template, ubah satu deskripsi, pilih Unggah CSV, dan periksa perubahan rekomendasi.

**Batasan penting**
- Tidak ada geocoding alamat, GPS browser, perhitungan rute jalan, prediksi omzet, atau verifikasi otomatis usaha.
- Kontur lokal disertakan dalam repo; komponen web tertentu tetap dapat memerlukan aset CDN. Jangan menganggap aplikasi ini sepenuhnya offline. OpenStreetMap memerlukan internet.
- Jarak memakai model bola bumi; titik acuan ditentukan pengguna, bukan lokasi perangkat.
- Unggahan dan indeks berada di memori sesi. Refresh/restart atau sesi berakhir dapat menghapus keadaan. File tidak disimpan permanen oleh kode aplikasi.
- Batas 2.000 baris adalah pagar praktikum, bukan jaminan kapasitas untuk produksi.
- Pengujian otomatis menguji perilaku perangkat lunak. Enam kueri evaluasi hanya sanity check sintetis, bukan bukti akurasi lapangan.

**Dokumen paket proyek**
`README.md`, `docs/LAPORAN_PROYEK.md` (juga DOCX/PDF), `docs/PENGUJIAN.md`, `docs/VIDEO_PRESENTASI.md`, dan `docs/DEPLOYMENT.md`.
""")
    st.code("python -m pip install -r requirements.txt\npython -m streamlit run app.py", language="bash")
    st.caption("Made with Natural Earth • OpenStreetMap contributors untuk peta jalan • NusaPeta v1.0 / 2026.")

st.html('<div class="page-footer"><span>NUSAPETA / MEMETAKAN RUANG, MEMBUKA PELUANG.</span><span>PYTHON + STREAMLIT · STUDENT EDITION</span></div>')
