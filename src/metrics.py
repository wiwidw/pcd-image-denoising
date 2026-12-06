"""Fungsi metrik: MSE, PSNR, SSIM.

Dipakai oleh hitung_metrik.py (dan boleh dipakai uji_*.py).
"""
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity


def baca_abu(path):
    """Baca citra apa pun (gif/png/jpg) sebagai array uint8 grayscale."""
    with Image.open(path) as im:
        return np.array(im.convert("L"), dtype=np.uint8)


def hitung_mse_psnr(img_asli, img_proses, max_pixel=255.0):
    if img_asli.shape != img_proses.shape:
        raise ValueError(f"Ukuran berbeda: {img_asli.shape} vs {img_proses.shape}")

    asli = img_asli.astype(np.float64)
    proses = img_proses.astype(np.float64)

    mse = np.mean((asli - proses) ** 2)
    if mse == 0:
        return 0.0, float("inf")

    psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
    return mse, psnr


def hitung_ssim(img_asli, img_proses):
    """SSIM scikit-image (jendela 7x7 bawaan), data_range=255 untuk citra 8-bit."""
    return structural_similarity(img_asli, img_proses, data_range=255)


def hitung_semua(img_asli, img_proses):
    """Mengembalikan (mse, psnr, ssim)."""
    mse, psnr = hitung_mse_psnr(img_asli, img_proses)
    return mse, psnr, hitung_ssim(img_asli, img_proses)