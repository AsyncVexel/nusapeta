"""Bangun ulang data demo deterministik. Tidak mengambil data usaha nyata."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
# Kota adalah kota/kawasan referensi; titik kampus perkiraan, bukan hasil survei.
CITIES = [
    ("MDN", "Medan", "Sumatera Utara", "Universitas Sumatera Utara", 3.5656, 98.6564, "https://www.usu.ac.id", "riset kesehatan sains teknik"),
    ("PDG", "Padang", "Sumatera Barat", "Universitas Andalas", -0.9144, 100.4587, "https://www.unand.ac.id", "riset pertanian sains ekonomi"),
    ("PLB", "Palembang", "Sumatera Selatan", "Universitas Sriwijaya — Kampus Bukit", -2.9831, 104.7331, "https://unsri.ac.id", "riset pendidikan ekonomi teknik"),
    ("JKT", "Jakarta Timur", "DKI Jakarta", "Universitas Negeri Jakarta", -6.1944, 106.8795, "https://www.unj.ac.id", "riset pendidikan bahasa olahraga"),
    ("BDG", "Bandung", "Jawa Barat", "Institut Teknologi Bandung", -6.8915, 107.6107, "https://www.itb.ac.id", "riset teknik informatika desain"),
    ("YGY", "Sleman", "DI Yogyakarta", "Universitas Gadjah Mada", -7.7714, 110.3775, "https://ugm.ac.id", "riset teknik informatika sosial kolaborasi Yogyakarta"),
    ("SBY", "Surabaya", "Jawa Timur", "Institut Teknologi Sepuluh Nopember", -7.2819, 112.7956, "https://www.its.ac.id", "riset teknik informatika maritim"),
    ("DPS", "Denpasar", "Bali", "Universitas Udayana — Kampus Sudirman", -8.6726, 115.2238, "https://www.unud.ac.id", "riset pariwisata kesehatan budaya"),
    ("PTK", "Pontianak", "Kalimantan Barat", "Universitas Tanjungpura", -0.0605, 109.3451, "https://www.untan.ac.id", "riset kehutanan teknik ekonomi"),
    ("SMD", "Samarinda", "Kalimantan Timur", "Universitas Mulawarman", -0.4662, 117.1543, "https://www.unmul.ac.id", "riset kehutanan lingkungan pendidikan"),
    ("MKS", "Makassar", "Sulawesi Selatan", "Universitas Hasanuddin", -5.1333, 119.4889, "https://www.unhas.ac.id", "riset kelautan teknik kesehatan"),
    ("JPR", "Jayapura", "Papua", "Universitas Cenderawasih — Kawasan Waena", -2.5724, 140.6473, "https://www.uncen.ac.id", "riset budaya lingkungan pendidikan Papua"),
]
BUSINESSES = {
    "MDN": [
        ("Kopi Langit Deli", "Kuliner", "Kedai kopi lokal dengan wifi dan meja belajar. Skenario ruang kerja mahasiswa.", "kopi wifi belajar diskusi"),
        ("Anyam Deli", "Kerajinan", "Simulasi usaha keranjang rotan dan suvenir anyaman buatan tangan.", "rotan anyaman suvenir keranjang"),
    ],
    "PDG": [
        ("Rendang Rantau", "Kuliner", "Simulasi dapur rendang dengan bumbu Minang, katering, dan paket oleh-oleh.", "rendang bumbu minang katering oleh oleh"),
        ("Tenun Minang", "Fesyen", "Simulasi studio kain tenun dan busana bermotif tradisional Minang.", "tenun kain busana minang"),
    ],
    "PLB": [
        ("Dapur Pempek", "Kuliner", "Simulasi usaha pempek ikan dengan pilihan paket makan dan oleh-oleh.", "pempek ikan kuliner oleh oleh"),
        ("Songket Musi", "Kerajinan", "Simulasi kerajinan songket dan suvenir kain untuk pameran karya lokal.", "songket kain suvenir pameran"),
    ],
    "JKT": [
        ("Kopi Sudut Karya", "Kuliner", "Kedai kopi contoh dengan wifi, meja belajar, dan ruang diskusi komunitas.", "kopi wifi belajar komunitas"),
        ("Cetak Kampus", "Jasa", "Simulasi jasa cetak poster, fotokopi, dan jilid skripsi mahasiswa.", "cetak poster jilid skripsi fotokopi"),
    ],
    "BDG": [
        ("Kopi Ruang Tumbuh", "Kuliner", "Kedai kopi contoh dengan wifi, meja belajar, dan ruang kerja kreatif.", "kopi wifi belajar diskusi kreatif"),
        ("Kriya Bambu", "Kerajinan", "Simulasi studio kerajinan bambu, lampu hias, dan lokakarya desain produk.", "bambu lampu hias desain kerajinan"),
    ],
    "YGY": [
        ("Kopi Sela", "Kuliner", "Kedai kopi contoh dengan wifi untuk belajar dan diskusi mahasiswa di kawasan Yogyakarta.", "kopi wifi belajar Yogyakarta"),
        ("Batik Reka", "Fesyen", "Simulasi studio batik tulis dengan pewarna alami dan lokakarya kain.", "batik tulis pewarna alami kain lokakarya"),
    ],
    "SBY": [
        ("Roti Pagi", "Kuliner", "Simulasi usaha roti, kue, dan paket sarapan untuk kegiatan mahasiswa.", "roti kue sarapan snack"),
        ("Laundry Saku", "Jasa", "Simulasi layanan laundry pakaian, cuci setrika, dan antar jemput area kampus.", "laundry pakaian cuci setrika"),
    ],
    "DPS": [
        ("Anyam Lontar", "Kerajinan", "Simulasi kerajinan anyaman daun lontar dan suvenir dekorasi.", "anyaman lontar suvenir dekorasi"),
        ("Kain Senja", "Fesyen", "Simulasi usaha kain endek dan busana kasual bermotif Bali.", "endek kain busana bali"),
    ],
    "PTK": [
        ("Kopi Khatulistiwa", "Kuliner", "Kedai kopi contoh dengan wifi dan meja untuk belajar serta pertemuan kecil.", "kopi wifi belajar diskusi"),
        ("Tenun Kapuas", "Kerajinan", "Simulasi studio tenun dan suvenir berbahan kain untuk pameran lokal.", "tenun kain suvenir kapuas"),
    ],
    "SMD": [
        ("Cetak Mahakam", "Jasa", "Simulasi jasa cetak poster, jilid skripsi, stiker, dan materi presentasi.", "cetak poster jilid skripsi stiker"),
        ("Manik Borneo", "Kerajinan", "Simulasi kerajinan manik, gelang, dan aksesori buatan tangan.", "manik gelang aksesori kerajinan"),
    ],
    "MKS": [
        ("Rasa Pisang", "Kuliner", "Simulasi usaha pisang epe dan paket kudapan untuk acara komunitas.", "pisang epe kudapan kuliner"),
        ("Jahit Pinisi", "Jasa", "Simulasi jasa jahit, reparasi pakaian, dan pembuatan seragam komunitas.", "jahit pakaian seragam reparasi"),
    ],
    "JPR": [
        ("Noken Cerita", "Kerajinan", "Simulasi kerajinan noken rajut Papua dan lokakarya tas serat.", "noken rajut papua tas serat"),
        ("Roti Timur", "Kuliner", "Simulasi usaha roti sagu, kue, dan kudapan lokal untuk kegiatan kampus.", "roti sagu kue kudapan"),
    ],
}


def main():
    rows = []
    for code, city, province, campus, lat, lon, url, topics in CITIES:
        for i, (name, category, description, keywords) in enumerate(BUSINESSES[code], 1):
            # Offset deterministik dari kawasan kampus, bukan geolokasi usaha nyata.
            rows.append({
                "id": f"U-{code}-{i:02}", "nama": name + " (Demo)", "jenis": "UMKM",
                "kategori": category, "kota": city, "provinsi": province,
                "latitude": round(lat + (0.007 if i == 1 else -0.011), 5),
                "longitude": round(lon + (0.009 if i == 1 else -0.007), 5),
                "deskripsi": description, "status_data": "Contoh sintetis",
                "sumber": "Skenario pembelajaran NusaPeta; bukan data usaha nyata.",
                "alamat": f"Titik simulasi sekitar {city}; bukan alamat usaha.",
                "kata_kunci": keywords,
            })
        rows.append({
            "id": f"K-{code}-01", "nama": campus, "jenis": "Kampus", "kategori": "Pendidikan",
            "kota": city, "provinsi": province, "latitude": lat, "longitude": lon,
            "deskripsi": f"Titik referensi kampus untuk skenario {topics}. Kata kunci pembelajaran, bukan informasi program resmi.",
            "status_data": "Referensi kampus",
            "sumber": f"Referensi nama: {url}; koordinat perkiraan, belum diverifikasi lapangan.",
            "alamat": "Koordinat perkiraan kawasan kampus; bukan gerbang masuk.",
            "kata_kunci": topics + " kampus universitas kuliah mahasiswa kolaborasi",
        })
    with (ROOT / "data/lokasi.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (ROOT / "data/template_lokasi.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows([rows[12], rows[14]])
    cases = [
        {"query": "kopi wifi belajar", "origin": [-7.7714, 110.3775], "relevant_ids": [f"U-{c}-01" for c in ["MDN", "JKT", "BDG", "YGY", "PTK"]]},
        {"query": "batik tulis pewarna alami", "origin": [-7.7714, 110.3775], "relevant_ids": ["U-YGY-02"]},
        {"query": "cetak poster jilid skripsi", "origin": [-6.1944, 106.8795], "relevant_ids": ["U-JKT-02", "U-SMD-01"]},
        {"query": "noken rajut papua", "origin": [-2.5724, 140.6473], "relevant_ids": ["U-JPR-01"]},
        {"query": "rendang bumbu minang", "origin": [-0.9144, 100.4587], "relevant_ids": ["U-PDG-01"]},
        {"query": "riset teknik informatika", "origin": [-6.8915, 107.6107], "relevant_ids": ["K-BDG-01", "K-YGY-01", "K-SBY-01"]},
    ]
    (ROOT / "data/evaluation_queries.json").write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(rows)} titik contoh dibuat: 24 UMKM sintetis, 12 kampus referensi.")


if __name__ == "__main__":
    main()
