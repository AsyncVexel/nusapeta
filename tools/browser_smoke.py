"""Uji browser nyata pada basemap lokal; tidak mengunduh tile OSM otomatis.

Terminal 1: python -m streamlit run app.py
Terminal 2: python tools/browser_smoke.py
Persiapan: pip install -r requirements-dev.txt; python -m playwright install chromium
Linux dapat memerlukan: python -m playwright install-deps chromium
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidence"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8501")
    parser.add_argument("--ignore-https-errors", action="store_true", help="Hanya untuk sandbox uji dengan proxy sertifikat; bukan konfigurasi aplikasi produksi.")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    checks = []
    js_errors = []

    def record(name, detail):
        checks.append({"name": name, "status": "PASS", "detail": detail})
        print("PASS", name)

    expect.set_options(timeout=30000)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1550, "height": 1500}, ignore_https_errors=args.ignore_https_errors)
        page.set_default_timeout(30000)
        page.on("pageerror", lambda error: js_errors.append(str(error)))
        response = page.goto(args.url, wait_until="domcontentloaded")
        assert response is not None and response.ok
        metrics = page.locator('[data-testid="stMetricValue"]')
        expect(metrics.first).to_have_text("36")
        frame = page.frame_locator('iframe[title="streamlit_folium.st_folium"]')
        expect(frame.locator(".nusa-cluster").first).to_be_visible(timeout=60000)
        page.wait_for_function('document.querySelector("iframe")?.height === "440"')
        assert metrics.all_inner_texts() == ["36", "24", "12", "12"]
        page.screenshot(path=str(OUT / "tampilan_peta.png"), full_page=True)
        record("Muat awal & Leaflet", "HTTP 200, metrik 36/24/12/12, cluster terlihat, tinggi iframe 440 px.")

        control = page.locator('[data-testid="stSelectbox"]').filter(has=page.get_by_text("Kota / kawasan", exact=True))
        control.get_by_role("combobox").click()
        page.get_by_role("option", name="Bandung", exact=True).click()
        expect(metrics.first).to_have_text("3")
        expect(frame.locator(".nusa-marker")).to_have_count(3)
        record("Filter kota", "Bandung menghasilkan 3 titik dan 3 marker individual.")

        # Urutan DOM marker dapat berubah saat animasi cluster; pilih ikon kampus.
        campus_marker = frame.locator('.nusa-marker:has(path[d^="M3 9"])')
        campus_marker.click()
        expect(page.locator(".detail-title")).to_have_text("Institut Teknologi Bandung")
        expect(frame.locator(".nusa-marker")).to_have_count(3)
        campus_marker.click()
        expect(frame.locator(".leaflet-popup-content")).to_contain_text("Institut Teknologi Bandung")
        record("Klik marker & popup", "Marker kampus memperbarui detail; klik kembali membuka popup kampus.")

        page.get_by_role("button", name="Atur ulang filter", exact=True).click()
        expect(metrics.first).to_have_text("36")
        page.get_by_role("tab", name="Rekomendasi ML", exact=True).click()
        query = page.get_by_label("Apa yang Anda cari?", exact=True)
        query.fill("batik tulis pewarna alami")
        query.press("Enter")
        expect(page.locator(".rank-title").first).to_have_text("Batik Reka (Demo)")
        record("Rekomendasi relevan", "Kueri batik menempatkan Batik Reka (Demo) pada peringkat pertama.")
        query.fill("kopi wifi belajar")
        query.press("Enter")
        expect(page.locator(".rank-title").first).to_have_text("Kopi Sela (Demo)")
        page.screenshot(path=str(OUT / "tampilan_rekomendasi.png"), full_page=True)
        query.fill("xyzzzy987654")
        query.press("Enter")
        expect(page.get_by_text("Belum ada kecocokan kata", exact=False)).to_be_visible()
        expect(page.locator(".rank-title")).to_have_count(0)
        record("Kueri tidak dikenal", "Pesan tanpa kecocokan ditampilkan; tidak ada rekomendasi palsu.")

        page.get_by_role("tab", name="Data & ekspor", exact=True).click()
        with TemporaryDirectory() as tmp:
            with page.expect_download() as event:
                page.get_by_role("button", name="↓ CSV hasil filter", exact=True).click()
            target = Path(tmp) / "hasil.csv"
            event.value.save_as(target)
            assert len(pd.read_csv(target)) == 36
            with page.expect_download() as event:
                page.get_by_role("button", name="↓ GeoJSON hasil filter", exact=True).click()
            target = Path(tmp) / "hasil.geojson"
            event.value.save_as(target)
            geo = json.loads(target.read_text())
            assert len(geo["features"]) == 36
            assert geo["features"][0]["geometry"]["coordinates"][0] > 94
        record("Unduh CSV & GeoJSON", "Kedua unduhan dapat diparse, masing-masing 36 titik; GeoJSON lon-lat.")

        page.get_by_text("Unggah CSV", exact=True).click()
        upload = page.locator('input[type="file"]')
        upload.set_input_files(str(ROOT / "data/template_lokasi.csv"))
        expect(metrics.first).to_have_text("2")
        record("Unggah valid", "Template mengganti dataset sesi menjadi 2 titik.")
        hostile = pd.read_csv(ROOT / "data/template_lokasi.csv")
        hostile.loc[0, "nama"] = "${window.__nusapeta_xss=1} <script>alert(1)</script>"
        upload.set_input_files({"name": "uji_teks.csv", "mimeType": "text/csv", "buffer": hostile.to_csv(index=False).encode()})
        page.get_by_role("tab", name="Jelajah peta", exact=True).click()
        expect(page.locator(".detail-title")).to_contain_text("${window.__nusapeta_xss=1}")
        expect(frame.locator(".nusa-marker")).to_have_count(2)
        map_frame = next(f for f in page.frames if "streamlit_folium" in f.url)
        assert map_frame.evaluate("window.__nusapeta_xss === undefined")
        record("Teks berbahaya dinetralkan", "HTML dan interpolasi template literal Folium ditampilkan sebagai teks; payload tidak dijalankan.")
        invalid = pd.read_csv(ROOT / "data/template_lokasi.csv")
        invalid.loc[0, "latitude"] = 110.0
        upload.set_input_files({"name": "koordinat_salah.csv", "mimeType": "text/csv", "buffer": invalid.to_csv(index=False).encode()})
        expect(page.get_by_text("Koordinat di luar pagar kewajaran Indonesia", exact=False)).to_be_visible()
        record("Unggah invalid", "Latitude 110 ditolak dengan pesan jelas, bukan crash atau penghapusan baris diam-diam.")
        page.get_by_text("Data contoh", exact=True).click()
        expect(metrics.first).to_have_text("36")
        assert not page.locator('[data-testid="stException"]').count()
        record("Pemulihan setelah error", "Kembali ke Data contoh menampilkan 36 titik tanpa exception Streamlit.")
        assert not js_errors, js_errors

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, ignore_https_errors=args.ignore_https_errors)
        mobile.set_default_timeout(30000)
        mobile.on("pageerror", lambda error: js_errors.append(str(error)))
        mobile.goto(args.url)
        expect(mobile.locator('[data-testid="stMetricValue"]').first).to_have_text("36")
        collapse = mobile.locator('[data-testid="stSidebarCollapseButton"] button')
        if collapse.is_visible():
            collapse.click()
        mobile.wait_for_function('document.querySelector("[data-testid=stSidebar]").getBoundingClientRect().right <= 1')
        expect(mobile.locator("h1")).to_contain_text("Potensi lokal")
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        mobile.screenshot(path=str(OUT / "tampilan_mobile.png"), full_page=True)
        assert not js_errors, js_errors
        record("Viewport mobile", "390×844: judul dan metrik tersedia, tidak ada overflow horizontal dokumen.")
        browser.close()

    report = {
        "run_utc": datetime.now(timezone.utc).isoformat(), "url": args.url,
        "browser": "Playwright Chromium", "https_errors_ignored_for_sandbox": args.ignore_https_errors,
        "checks": checks, "passed": len(checks), "javascript_errors": js_errors,
        "scope": "Basemap lokal. Tidak menguji ketersediaan tile OSM, routing eksternal, pengguna serentak, atau deployment Cloud.",
    }
    (OUT / "browser_smoke.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(checks)} pemeriksaan browser lulus. Bukti: docs/evidence/browser_smoke.json")


if __name__ == "__main__":
    main()
