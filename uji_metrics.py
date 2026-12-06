"""Hitung MSE, PSNR, SSIM untuk semua hasil filter, lalu simpan ke CSV.

Jalankan dari folder utama proyek (yang berisi dataset/, results/, src/):
    python hitung_metrik.py

Membaca  : dataset/original/{id}.gif
           dataset/noisy/{id}_noise{lvl}_seed{seed}.png      (baseline "sebelum")
           hasil filter tiap metode (lihat HASIL di bawah)
Menulis  : results/metrics/hasil_semua.csv     (satu baris per percobaan)
           results/metrics/rata_rata.csv       (rata-rata per metode per level noise)
"""
import csv
from pathlib import Path

from src.metrics import baca_abu, hitung_semua

ROOT = Path(__file__).resolve().parent
ORIG_DIR = ROOT / "dataset" / "original"
NOISY_DIR = ROOT / "dataset" / "noisy"
OUT_DIR = ROOT / "results" / "metrics"

IMAGES = [8, 12, 24, 31, 48]
NOISE_LEVELS = [10, 30, 50, 70, 90]
SEEDS = [42, 43, 44]

# nama metode: (folder hasil, awalan nama file)
# Sesuaikan folder PSMF bila hasilnya ada di tempat lain
# (uji_psmf.py menyimpan ke results/images dengan awalan "psmf_").
HASIL = {
    "Noisy (sebelum filter)": (NOISY_DIR, ""),
    "SMF": (ROOT / "results" / "smf", ""),
    "DBA": (ROOT / "results" / "dba", ""),
    "PSMF": (ROOT / "results" / "images", "psmf_"),
    "PSMF_mod": (ROOT / "results" / "psmf_modified", ""),
}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    baris = []
    hilang = {}

    for nomor in IMAGES:
        asli = baca_abu(ORIG_DIR / f"{nomor}.gif")
        for lvl in NOISE_LEVELS:
            for seed in SEEDS:
                nama = f"{nomor}_noise{lvl}_seed{seed}.png"
                for metode, (folder, awalan) in HASIL.items():
                    path = folder / f"{awalan}{nama}"
                    if not path.is_file():
                        hilang.setdefault(metode, []).append(path.name)
                        continue
                    mse, psnr, ssim = hitung_semua(asli, baca_abu(path))
                    baris.append({
                        "metode": metode, "gambar": f"{nomor}.gif",
                        "noise_persen": lvl, "seed": seed,
                        "mse": round(mse, 4), "psnr": round(psnr, 4),
                        "ssim": round(ssim, 6),
                    })

    if not baris:
        raise SystemExit("Tidak ada citra hasil yang ditemukan. Cek folder di HASIL.")

    # Semua percobaan
    with open(OUT_DIR / "hasil_semua.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader()
        w.writerows(baris)

    # Rata-rata per metode per level noise
    print(f"{'Metode':24s} {'Noise':>5s} {'n':>3s} {'MSE':>10s} {'PSNR (dB)':>10s} {'SSIM':>8s}")
    print("-" * 66)
    ringkas = []
    for metode in HASIL:
        for lvl in NOISE_LEVELS:
            k = [b for b in baris if b["metode"] == metode and b["noise_persen"] == lvl]
            if not k:
                continue
            n = len(k)
            r = {
                "metode": metode, "noise_persen": lvl, "jumlah_percobaan": n,
                "rata_mse": round(sum(b["mse"] for b in k) / n, 2),
                "rata_psnr": round(sum(b["psnr"] for b in k) / n, 2),
                "rata_ssim": round(sum(b["ssim"] for b in k) / n, 4),
            }
            ringkas.append(r)
            print(f"{metode:24s} {lvl:>4d}% {n:>3d} {r['rata_mse']:>10.2f} "
                  f"{r['rata_psnr']:>10.2f} {r['rata_ssim']:>8.4f}")

    with open(OUT_DIR / "rata_rata.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(ringkas[0]))
        w.writeheader()
        w.writerows(ringkas)

    for metode, daftar in hilang.items():
        print(f"\nPERINGATAN: {metode}: {len(daftar)} file tidak ditemukan (contoh: {daftar[0]})")
    print(f"\nTersimpan di {OUT_DIR}")


if __name__ == "__main__":
    main()
