from matplotlib import pyplot as plt
from skimage import data, util
from scipy.ndimage import median_filter
import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
import sys
from pathlib import Path

from PIL import Image

nomor_uji = "8"
if len(sys.argv) > 3 and sys.argv[3].isdigit():
    nomor_uji = sys.argv[3]

lokasi_gambar = f"dataset/original/{nomor_uji}.gif"
with Image.open(lokasi_gambar) as gambar:
    asli = np.array(gambar.convert("L"))

print(f"Gambar uji: {lokasi_gambar} | Ukuran: {asli.shape}")
tingkat_noise = float(sys.argv[1]) if len(sys.argv) > 1 else 0.90
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42

bernoise = util.random_noise(asli, mode="s&p", amount=tingkat_noise, rng=seed)
print(f"\nNoise {tingkat_noise:.0%} | Seed {seed}")

fig, panel = plt.subplots(1, 2)
panel[0].imshow(asli, cmap="gray")
panel[0].set_title("Gambar asli")
panel[1].imshow(bernoise, cmap="gray")
panel[1].set_title(f"Salt-and-pepper {tingkat_noise:.0%}")

for gambar in panel:
    gambar.axis("off")

plt.tight_layout()
piksel = util.img_as_ubyte(bernoise).astype("int16")
folder_noise = Path("dataset/noisy")
folder_noise.mkdir(parents=True, exist_ok=True)

nomor_gambar = Path(lokasi_gambar).stem
persen_noise = round(tingkat_noise * 100)
file_noise = folder_noise / f"{nomor_gambar}_noise{persen_noise}_seed{seed}.png"

Image.fromarray(piksel.astype("uint8")).save(file_noise)
print(f"Gambar bernoise tersimpan: {file_noise}")
median_lokal = median_filter(piksel, size=3, mode="nearest")
selisih = abs(piksel - median_lokal)
kandidat_noise = selisih >= 40
rasio_noise = kandidat_noise.mean()
ukuran_jendela = 3 if rasio_noise <= 0.25 else 5
ambang_deteksi = 65 - 50 * rasio_noise

print(f"Jendela deteksi: {ukuran_jendela} x {ukuran_jendela}")
print(f"Ambang deteksi: {ambang_deteksi:.2f}")
citra_kerja = piksel.copy()
terdeteksi = np.zeros_like(piksel, dtype=bool)

for putaran in range(1, 4):
    median = median_filter(citra_kerja, size=ukuran_jendela, mode="nearest")
    selisih = np.abs(citra_kerja - median)
    piksel_baru = (selisih >= ambang_deteksi) & (~terdeteksi)

    citra_kerja[piksel_baru] = median[piksel_baru]
    terdeteksi[piksel_baru] = True

    print(f"Putaran {putaran}: {piksel_baru.sum()} piksel baru")

print(f"Total piksel yang ditandai: {terdeteksi.sum()}")

print(f"Piksel yang dicurigai sebagai noise: {kandidat_noise.mean():.2%}")

plt.figure()
plt.imshow(terdeteksi, cmap="gray", vmin=0, vmax=1)
plt.title("Putih = piksel yang dicurigai sebagai noise")
plt.axis("off")
hasil = piksel.astype(float)
tersisa = terdeteksi.copy()

while tersisa.any():
    # Gunakan kondisi awal putaran untuk menghitung semua median.
    acuan = np.pad(hasil, 1, mode="edge")
    sehat = np.pad(~tersisa, 1, mode="edge")
    jumlah_awal = tersisa.sum()

    for y, x in np.argwhere(tersisa):
        area = acuan[y:y+3, x:x+3]
        tetangga_sehat = area[sehat[y:y+3, x:x+3]]

        if tetangga_sehat.size > 0:
            hasil[y, x] = np.median(tetangga_sehat)
            tersisa[y, x] = False

    if tersisa.sum() == jumlah_awal:
        break

print(f"Piksel yang masih menunggu perbaikan: {tersisa.sum()}")

plt.figure()
plt.imshow(hasil, cmap="gray", vmin=0, vmax=255)
plt.title("Hasil perbaikan PSMF")
plt.axis("off")
for nama, gambar in [("Sebelum PSMF", piksel), ("Sesudah PSMF", hasil)]:
    psnr = peak_signal_noise_ratio(asli, gambar, data_range=255)
    ssim = structural_similarity(asli, gambar, data_range=255)
    print(f"{nama}: PSNR = {psnr:.2f} dB, SSIM = {ssim:.4f}")
if len(sys.argv) == 1 or "--lihat" in sys.argv:
    plt.show()
else:
    plt.close("all")