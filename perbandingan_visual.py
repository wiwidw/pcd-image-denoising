from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parent

ORIGINAL = ROOT / "dataset" / "original"
NOISY = ROOT / "dataset" / "noisy"
RESULTS = ROOT / "results"
OUTPUT = RESULTS / "figures"

OUTPUT.mkdir(parents=True, exist_ok=True)

IMAGES = [8, 12, 24, 31, 48]
NOISE_LEVELS = [50, 70, 90]
SEED = 42

NAMA_CITRA = {
    8: "Kucing",
    12: "Potret",
    24: "Observatorium",
    31: "Lanskap",
    48: "Kapal layar"
}


def baca_gambar(path):
    if not path.is_file():
        raise FileNotFoundError(f"Gambar tidak ditemukan: {path}")

    with Image.open(path) as img:
        return img.convert("L")


def cari_psmf(nama):
    kandidat = [
        RESULTS / "images" / f"psmf_{nama}",
        RESULTS / "psmf" / nama,
        RESULTS / "psmf" / f"psmf_{nama}"
    ]

    for path in kandidat:
        if path.is_file():
            return path

    raise FileNotFoundError(
        f"Hasil PSMF tidak ditemukan: {nama}"
    )


for nomor in IMAGES:

    fig, axes = plt.subplots(
        3, 6,
        figsize=(15, 8)
    )

    judul = [
        "Citra Asli",
        "Noisy",
        "SMF (M0)",
        "DBA (M1)",
        "PSMF (M2)",
        "Modified PSMF (M3)"
    ]

    asli = ORIGINAL / f"{nomor}.gif"

    for baris, noise in enumerate(NOISE_LEVELS):

        nama = f"{nomor}_noise{noise}_seed{SEED}.png"

        paths = [
            asli,
            NOISY / nama,
            RESULTS / "smf" / nama,
            RESULTS / "dba" / nama,
            cari_psmf(nama),
            RESULTS / "psmf_modified" / nama
        ]

        for kolom, path in enumerate(paths):

            gambar = baca_gambar(path)
            ax = axes[baris, kolom]

            ax.imshow(
                gambar,
                cmap="gray",
                vmin=0,
                vmax=255
            )

            ax.set_xticks([])
            ax.set_yticks([])

            for spine in ax.spines.values():
                spine.set_visible(False)

            if baris == 0:
                ax.set_title(
                    judul[kolom],
                    fontsize=11,
                    fontweight="bold"
                )

            if kolom == 0:
                ax.set_ylabel(
                    f"Noise {noise}%",
                    fontsize=11,
                    fontweight="bold"
                )

    fig.suptitle(
        f"Perbandingan Visual Citra {nomor}.gif "
        f"({NAMA_CITRA[nomor]}) - Seed {SEED}",
        fontsize=15,
        fontweight="bold"
    )

    fig.tight_layout(rect=[0, 0, 1, 0.95])

    tujuan = OUTPUT / f"perbandingan_visual_{nomor}.png"

    fig.savefig(
        tujuan,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print(f"Berhasil: {tujuan}")

print()
print("Seluruh visualisasi selesai dibuat!")
