import numpy as np


def dba(piksel):
    """Decision-Based Algorithm (M1), Srinivasan & Ebenezer (2007).

    Input : array uint8 2D (citra bernoise)
    Output: array uint8 2D (citra hasil), ukuran sama dengan input

    Pemindaian baris demi baris, hasil piksel sebelumnya langsung dipakai
    piksel berikutnya (sama seperti implementasi MATLAB acuan).
    """
    Y = np.array(piksel, dtype=np.uint8)
    R, C = Y.shape

    # Hanya piksel bernilai 0 atau 255 yang diproses (piksel lain tidak berubah).
    # Daftar ini aman dibuat di awal karena nilai sebuah piksel baru berubah
    # saat piksel itu sendiri diproses.
    bernoise = (Y == 0) | (Y == 255)
    bernoise[0, :] = bernoise[-1, :] = False  # tepi diperbaiki di akhir
    bernoise[:, 0] = bernoise[:, -1] = False

    for i, j in np.argwhere(bernoise):  # urutan baris demi baris
        S = np.sort(Y[i - 1:i + 2, j - 1:j + 2], axis=None)  # 9 nilai terurut
        if S[0] < S[4] < S[8]:
            # median (S[4]) bukan 0/255: ganti dengan median
            Y[i, j] = S[4]
        else:
            # median tercemar noise: ganti dengan tetangga kiri
            Y[i, j] = Y[i, j - 1]

    # Koreksi tepi: salin dari baris/kolom di dalamnya
    Y[0, :] = Y[1, :]
    Y[R - 1, :] = Y[R - 2, :]
    Y[:, 0] = Y[:, 1]
    Y[:, C - 1] = Y[:, C - 2]
    return Y