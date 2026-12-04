import numpy as np
from scipy.ndimage import median_filter


def tandai_kandidat_awal(piksel):
    nilai = piksel.astype(np.int16)
    median = median_filter(nilai, size=3, mode="nearest")
    return np.abs(nilai - median) >= 40


def deteksi_noise(piksel, ukuran_jendela, ambang_deteksi):
    kerja = piksel.astype(np.int16)
    terdeteksi = np.zeros(kerja.shape, dtype=bool)

    for putaran in range(1, 4):
        median = median_filter(kerja, size=ukuran_jendela, mode="nearest")
        baru = (np.abs(kerja - median) >= ambang_deteksi) & ~terdeteksi
        kerja[baru] = median[baru]
        terdeteksi |= baru
        print(f"Putaran {putaran}: {baru.sum()} piksel baru")

    return terdeteksi


def perbaiki_piksel(piksel, terdeteksi):
    hasil = piksel.astype(float)
    tersisa = terdeteksi.copy()

    while tersisa.any():
        # Kedua salinan ini menyimpan keadaan pada awal putaran.
        nilai = np.pad(hasil, 1, mode="edge")
        rusak = np.pad(tersisa, 1, mode="edge")
        diperbaiki = 0

        for y, x in np.argwhere(tersisa):
            jendela = nilai[y:y + 3, x:x + 3]
            sehat = ~rusak[y:y + 3, x:x + 3]
            if sehat.any():
                hasil[y, x] = np.median(jendela[sehat])
                tersisa[y, x] = False
                diperbaiki += 1

        if diperbaiki == 0:
            break

    return hasil, int(tersisa.sum())


def psmf(piksel):
    rasio = tandai_kandidat_awal(piksel).mean()
    ukuran = 3 if rasio <= 0.25 else 5
    ambang = 65 - 50 * rasio
    print(f"Estimasi noise: {rasio:.2%} | Jendela: {ukuran}x{ukuran} | Ambang: {ambang:.2f}")

    terdeteksi = deteksi_noise(piksel, ukuran, ambang)
    hasil, tersisa = perbaiki_piksel(piksel, terdeteksi)
    print(f"Total ditandai: {terdeteksi.sum()} | Masih menunggu: {tersisa}")
    return hasil