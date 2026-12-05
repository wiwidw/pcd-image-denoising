import numpy as np

UKURAN_JENDELA = 3


def smf(piksel):
    """Standard Median Filter 3x3 (M0).

    Input : array uint8 2D (citra bernoise)
    Output: array uint8 2D (citra hasil), ukuran sama dengan input
    """
    citra = np.asarray(piksel, dtype=np.uint8)
    tinggi, lebar = citra.shape
    r = UKURAN_JENDELA // 2

    # Padding replikasi tepi, sama seperti psmf.py dan cv2.medianBlur
    pad = np.pad(citra, r, mode="edge")

    # Kumpulkan 9 nilai tetangga tiap piksel: bentuk (9, tinggi, lebar)
    jendela = np.stack(
        [
            pad[dy:dy + tinggi, dx:dx + lebar]
            for dy in range(UKURAN_JENDELA)
            for dx in range(UKURAN_JENDELA)
        ]
    )

    # Urutkan 9 nilai, ambil elemen ke-5 (indeks 4) sebagai median
    jendela.sort(axis=0)
    return jendela[UKURAN_JENDELA * UKURAN_JENDELA // 2]