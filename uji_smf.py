import os
import time
import cv2
import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim
from src.smf import smf

IMAGES = [8, 12, 24, 31, 48]
NOISE_LEVELS = [10, 30, 50, 70, 90]
SEEDS = [42, 43, 44]

ORIG_DIR = "dataset/original"
NOISY_DIR = "dataset/noisy"
OUT_DIR = "results/smf"
os.makedirs(OUT_DIR, exist_ok=True)

def run_benchmark():
    summary = {lvl: {"psnr": [], "ssim": [], "time": []} for lvl in NOISE_LEVELS}
    beda_cv2 = 0

    for img_id in IMAGES:
        orig_path = os.path.join(ORIG_DIR, f"{img_id}.gif")
        orig_img = np.array(Image.open(orig_path).convert("L"), dtype=np.uint8)

        for lvl in NOISE_LEVELS:
            for seed in SEEDS:
                noisy_name = f"{img_id}_noise{lvl}_seed{seed}.png"
                noisy_path = os.path.join(NOISY_DIR, noisy_name)
                noisy_img = np.array(Image.open(noisy_path).convert("L"), dtype=np.uint8)

                # Ukur waktu komputasi murni fungsi restorasi
                t_start = time.perf_counter()
                restored_img = smf(noisy_img)
                t_end = time.perf_counter()

                elapsed = t_end - t_start
                val_psnr = psnr(orig_img, restored_img, data_range=255)
                val_ssim = ssim(orig_img, restored_img, data_range=255)

                summary[lvl]["psnr"].append(val_psnr)
                summary[lvl]["ssim"].append(val_ssim)
                summary[lvl]["time"].append(elapsed)

                # Validasi terhadap OpenCV (harus identik)
                beda_cv2 += int(np.count_nonzero(restored_img != cv2.medianBlur(noisy_img, 3)))

                # Simpan hasil visual
                Image.fromarray(restored_img).save(os.path.join(OUT_DIR, noisy_name))

    print("Noise | PSNR (dB) | SSIM   | Waktu Rata-rata (detik)")
    print("-" * 55)
    for lvl in NOISE_LEVELS:
        avg_psnr = np.mean(summary[lvl]["psnr"])
        avg_ssim = np.mean(summary[lvl]["ssim"])
        avg_time = np.mean(summary[lvl]["time"])
        print(f"{lvl:>4}% | {avg_psnr:>9.2f} | {avg_ssim:.4f} | {avg_time:.4f}")
    print(f"\nPiksel beda dari cv2.medianBlur (total 75 citra): {beda_cv2} (harus 0)")

if __name__ == "__main__":
    run_benchmark()
