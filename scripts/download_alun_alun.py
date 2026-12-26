import json
import os
import urllib.request

OUTPUT_DIR = "references/alun_alun_lamongan"

IMAGES = [
    {"folder": "01_layout_overview", "filename": "high_angle_dari_bianglala_2026.jpg", "angle": "High-angle Maret 2026 dari atas bianglala: tata letak taman, jalan setapak, Toren Belanda, & gedung Pemkab", "url": "https://cdn.klikjatim.com/po-content/uploads/202603/1001285037.jpg"},
    {"folder": "01_layout_overview", "filename": "sudut_tribun_tangga_bianglala_masjid.avif", "angle": "Sudut tribun tangga warna-warni, pagar besi hitam, lampu taman, bianglala, & menara masjid", "url": "https://salsawisata.com/wp-content/uploads/2022/12/luas-alun-alun-lamongan.avif"},
    {"folder": "01_layout_overview", "filename": "jalan_lamongrejo_tulisan_lamongan.jpeg", "angle": "Siang hari dari Jl. Lamongrejo: tulisan Lamongan di taman depan, kanstin hitam-putih, pohon rindang", "url": "https://awsimages.detik.net.id/community/media/visual/2021/12/22/alun-alun-lamongan_169.jpeg?w=650"},
    {"folder": "02_bianglala", "filename": "bianglala_masjid_sejajar_1200px.jpg", "angle": "Siang hari (1200x898): bianglala penuh sejajar dengan dua menara Masjid Agung Lamongan", "url": "https://travelspromo.com/wp-content/uploads/2020/03/21-bianglala-dan-masjid-Donat-Bulat-e1639971296803-1200x898.jpg"},
    {"folder": "02_bianglala", "filename": "bianglala_tampak_depan_penuh.png", "angle": "Siang hari: tampak depan rangka putih bianglala, kabin biru-oranye, & tenda biru bawah", "url": "https://img.cnt.traveloka.com/tvlk/blog/2025/07/lamongan-mobile.png"},
    {"folder": "03_monumen_pesawat", "filename": "pesawat_nomad_closeup_bawah_samping.jpg", "angle": "Close-up bawah-samping pesawat Nomad P-806: 3 tiang beton melengkung, baling-baling, roda, & decal TNI AL", "url": "https://cdn.lentera.co/c/newscenter/lenteratoday/2021/02/IMG-20210224-WA0138.jpg"},
    {"folder": "03_monumen_pesawat", "filename": "pesawat_nomad_sudut_menjauh.jpg", "angle": "Sudut agak menjauh pesawat patroli dengan tiang lampu klasik & kanopi sekitar", "url": "https://lamongantourism.com/wp-content/uploads/2018/11/alun-alun-lamongan-3.jpg"},
    {"folder": "04_fasilitas_taman", "filename": "gerbang_pintu_masuk_utama.jpg", "angle": "Siang hari: gerbang pintu masuk Alun-Alun (struktur putih-hitam-oranye, zebra cross, rambu jalan)", "url": "http://lamongantourism.com/wp-content/uploads/2018/04/Alun-Alun-1.jpg"},
    {"folder": "04_fasilitas_taman", "filename": "playground_struktur_melengkung.webp", "angle": "Siang hari: area playground & duduk beton bercat hijau-kuning di bawah pohon rindang", "url": "https://asset.tribunnews.com/RiF6Gl9De_vGriydcaWadddSfWM=/1200x675/filters:upscale():quality(30):format(webp):focal(0.5x0.5:0.5x0.5)/surabaya/foto/bank/originals/wahanan-mainan-di-alun-alun-lamongan.jpg"},
    {"folder": "04_fasilitas_taman", "filename": "playground_perosotan_pohon_palem.jpg", "angle": "Siang hari: sudut lain playground (perosotan biru-merah, pohon palem tengah, rangka panjat)", "url": "http://lamongantourism.com/wp-content/uploads/2018/11/alun-alun-lamongan-2.jpg"},
    {"folder": "04_fasilitas_taman", "filename": "lapangan_basket_siang.jpg", "angle": "Siang hari: lapangan basket lantai merah-hijau, tiang ring lengkung, & bangunan latar belakang", "url": "https://travelspromo.com/wp-content/uploads/2020/03/21-lapangan-basket-Pardi-Majumapan.jpg"},
    {"folder": "04_fasilitas_taman", "filename": "kolam_air_mancur_tengah.jpg", "angle": "Detail kolam air mancur memanjang dengan pagar besi stainless & nozel air", "url": "https://cdn.timesmedia.co.id/images/2019/02/15/Air-Mancur-menari-di-lamongan.jpg"},
    {"folder": "05_bangunan_sekitar", "filename": "toren_menara_air_belanda_1200px.jpg", "angle": "Siang hari (1200px): detail menara air Toren Belanda putih krem, jendela oval, & kisi atas", "url": "https://awsimages.detik.net.id/community/media/visual/2021/12/03/toren-air-di-lamongan-peninggalan-belanda_34.jpeg?w=1200"},
    {"folder": "05_bangunan_sekitar", "filename": "titik_nol_km_lamongan.jpg", "angle": "Siang hari: penanda Titik Nol KM Lamongan", "url": "https://jatimnow.com/po-content/uploads/202212/img-20221226-wa0001.jpg"},
    {"folder": "05_bangunan_sekitar", "filename": "pendopo_lokatantra_siang.jpg", "angle": "Siang hari: bangunan Pendopo Lokatantra (atap joglo genteng cokelat, tiang putih, paving luas)", "url": "https://beritajatim.com/wp-content/uploads/2022/12/alun-alun-lamongan1.jpg"},
    {"folder": "05_bangunan_sekitar", "filename": "masjid_agung_fasad_depan.jpeg", "angle": "Siang hari: fasad depan Masjid Agung Lamongan dengan huruf timbul hijau-kuning & ornamen emas", "url": "https://awsimages.detik.net.id/community/media/visual/2020/07/24/masjid-agung-lamongan_169.jpeg?w=600&q=90"},
    {"folder": "05_bangunan_sekitar", "filename": "masjid_agung_wide_ornamen.jpg", "angle": "Siang hari: sudut lebih lebar Masjid Agung Lamongan & detail ornamen menara", "url": "https://travelspromo.com/wp-content/uploads/2020/03/21-masjid-agung-Nur-Rahman.jpg"},
    {"folder": "06_prop_sekitar", "filename": "trotoar_paving_pkl_2026.webp", "angle": "Juni 2026: referensi tekstur paving trotoar, gerobak PKL, & motor matic kawasan kota Lamongan", "url": "https://cdn-jpr.jawapos.com/images/36/2026/06/30/masuk-ke-halaman-pasar-tingkat-pkl-yang-biasanya-mangkal-di-trotoar-mulai-kemarin-dipindahkan-ke-halaman-pasar-baru-lamongan-gamal-aradar-lamongan-GVfJZ.webp"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
}

manifest = []
ok_count = 0

for item in IMAGES:
    target_dir = os.path.join(OUTPUT_DIR, item["folder"])
    os.makedirs(target_dir, exist_ok=True)
    out_path = os.path.join(target_dir, item["filename"])
    req = urllib.request.Request(item["url"], headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        with open(out_path, "wb") as f:
            f.write(data)
        status = "ok"
        ok_count += 1
        print(f"[OK] {item['folder']}/{item['filename']} ({len(data)} bytes)")
    except Exception as e:
        status = f"failed: {e}"
        print(f"[GAGAL] {item['folder']}/{item['filename']} -> {e}")
    manifest.append({**item, "local_path": out_path, "status": status})

manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print(f"\nSelesai: {ok_count}/{len(IMAGES)} gambar berhasil diunduh.")
print(f"Manifest tersimpan di: {manifest_path}")
