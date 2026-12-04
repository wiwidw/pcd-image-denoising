import argparse
import time
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from skimage.util import img_as_ubyte, random_noise

from src.psmf import psmf


ROOT = Path(__file__).resolve().parent


def baca_abu(path):
    with Image.open(path) as gambar:
        return np.array(gambar.convert("L"))


def tampilkan_metrik(label, asli, citra):
    psnr = peak_signal_noise_ratio(asli, citra, data_range=255)
    ssim = structural_similarity(asli, citra, data_range=255)
    print(f"{label}: PSNR = {psnr:.2f} dB, SSIM = {ssim:.4f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("noise", type=float, help="Contoh: 0.10 untuk 10%%")
    parser.add_argument("seed", type=int)
    parser.add_argument("nomor", type=int, help="Nomor GIF, misalnya 8")
    args = parser.parse_args()

    if not 0 <= args.noise <= 1:
        parser.error("Noise harus antara 0 dan 1. Contoh: 0.10")

    sumber = ROOT / "dataset" / "original" / f"{args.nomor}.gif"
    if not sumber.is_file():
        parser.error(f"Gambar asli belum ditemukan di {sumber}")
    asli = baca_abu(sumber)

    nama = f"{args.nomor}_noise{args.noise * 100:g}_seed{args.seed}.png"
    file_noisy = ROOT / "dataset" / "noisy" / nama

    if file_noisy.is_file():
        noisy = baca_abu(file_noisy)
    else:
        acak = random_noise(asli, mode="s&p", amount=args.noise, rng=args.seed)
        noisy = img_as_ubyte(acak)
        file_noisy.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(noisy).save(file_noisy)

    if noisy.shape != asli.shape:
        parser.error(f"Ukuran {file_noisy.name} berbeda dari {sumber.name}")

    print(f"Input: {sumber.name} | Noisy: {file_noisy.name}")

    mulai = time.perf_counter()
    hasil = psmf(noisy)
    selesai = time.perf_counter()

    waktu_komputasi = selesai - mulai

    tampilkan_metrik("Sebelum PSMF", asli, noisy)
    tampilkan_metrik("Sesudah PSMF", asli, hasil)

    print(f"Waktu komputasi PSMF: {waktu_komputasi:.4f} detik")

    tujuan = ROOT / "results" / "images" / f"psmf_{nama}"
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.rint(hasil).astype(np.uint8)).save(tujuan)
    print(f"Hasil gambar: {tujuan}")


if __name__ == "__main__":
    main()