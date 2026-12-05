import csv
import re
import zipfile
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
ZIP_PATH = ROOT / "hasil_psmf.zip"
OUTPUT = ROOT / "results" / "metrics"

OUTPUT.mkdir(parents=True, exist_ok=True)

data = []


def baca_teks(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")

    if b"\x00" in raw:
        return raw.decode("utf-16-le")

    return raw.decode("utf-8-sig")


def angka(nilai):
    return float(nilai.replace(",", "."))


def ambil_metrik(teks, label):
    pola = (
        rf"{label}\s*PSMF\s*:\s*"
        r"PSNR\s*=\s*([\d.,]+)\s*dB\s*,\s*"
        r"SSIM\s*=\s*([-]?[\d.,]+)"
    )

    hasil = re.search(pola, teks, re.IGNORECASE)

    if hasil is None:
        raise ValueError(f"Metrik {label} PSMF tidak ditemukan")

    return angka(hasil.group(1)), angka(hasil.group(2))


with zipfile.ZipFile(ZIP_PATH, "r") as arsip:

    for nama in arsip.namelist():

        cocok = re.fullmatch(
            r"psmf_(\d+)_noise([\d.]+)_seed(\d+)\.txt",
            Path(nama).name
        )

        if cocok is None:
            continue

        gambar = int(cocok.group(1))
        noise = round(float(cocok.group(2)) * 100)
        seed = int(cocok.group(3))

        teks = baca_teks(arsip.read(nama))

        try:
            psnr_awal, ssim_awal = ambil_metrik(
                teks, "Sebelum"
            )

            psnr_akhir, ssim_akhir = ambil_metrik(
                teks, "Sesudah"
            )

        except ValueError as error:
            raise ValueError(f"{nama}: {error}")

        data.append({
            "metode": "PSMF",
            "gambar": f"{gambar}.gif",
            "noise_persen": noise,
            "seed": seed,
            "psnr_sebelum": psnr_awal,
            "ssim_sebelum": ssim_awal,
            "psnr_sesudah": psnr_akhir,
            "ssim_sesudah": ssim_akhir
        })


# Memeriksa kelengkapan 75 kombinasi pengujian

target = {
    (f"{gambar}.gif", noise, seed)
    for gambar in [8, 12, 24, 31, 48]
    for noise in [10, 30, 50, 70, 90]
    for seed in [42, 43, 44]
}

aktual = {
    (d["gambar"], d["noise_persen"], d["seed"])
    for d in data
}

if len(data) != 75 or aktual != target:
    raise ValueError(
        "Kombinasi pengujian tidak lengkap atau tidak sesuai. "
        f"Jumlah data terbaca: {len(data)}"
    )


# Mengurutkan hasil

data.sort(
    key=lambda d: (
        d["noise_persen"],
        int(d["gambar"].split(".")[0]),
        d["seed"]
    )
)


# Menyimpan seluruh hasil pengujian

file_hasil = OUTPUT / "hasil_psmf.csv"

with open(file_hasil, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(data[0]))
    writer.writeheader()
    writer.writerows(data)


# Menghitung rata-rata setiap level noise

ringkasan = []

for noise in [10, 30, 50, 70, 90]:

    kelompok = [
        d for d in data
        if d["noise_persen"] == noise
    ]

    ringkasan.append({
        "metode": "PSMF",
        "noise_persen": noise,
        "jumlah_percobaan": len(kelompok),
        "rata_psnr_sebelum": round(
            mean(d["psnr_sebelum"] for d in kelompok), 2
        ),
        "rata_ssim_sebelum": round(
            mean(d["ssim_sebelum"] for d in kelompok), 4
        ),
        "rata_psnr_sesudah": round(
            mean(d["psnr_sesudah"] for d in kelompok), 2
        ),
        "rata_ssim_sesudah": round(
            mean(d["ssim_sesudah"] for d in kelompok), 4
        )
    })


file_ringkasan = OUTPUT / "rata_rata_psmf.csv"

with open(file_ringkasan, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(ringkasan[0]))
    writer.writeheader()
    writer.writerows(ringkasan)


# Menampilkan hasil di terminal

print("=" * 60)
print("REKAP HASIL PENGUJIAN PSMF")
print("=" * 60)

print(f"Total percobaan: {len(data)}")
print()

for d in ringkasan:
    print(
        f"Noise {d['noise_persen']}% | "
        f"PSNR: {d['rata_psnr_sesudah']:.2f} dB | "
        f"SSIM: {d['rata_ssim_sesudah']:.4f} | "
        f"Percobaan: {d['jumlah_percobaan']}"
    )

print()
print("Rekap berhasil dibuat!")
print(f"Data lengkap: {file_hasil}")
print(f"Rata-rata: {file_ringkasan}")
