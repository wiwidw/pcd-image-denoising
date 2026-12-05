import numpy as np
from scipy.ndimage import median_filter

def psmf_modified(noisy_img: np.ndarray) -> np.ndarray:
    """
    Progressive Switching Median Filter dengan Modifikasi Aturan Deteksi &
    Penggantian Piksel Adaptif (Hybrid PSMF-DBA).
    """
    img = noisy_img.astype(np.float64)
    rows, cols = img.shape

    med_init = median_filter(img, size=3, mode='reflect')
    candidates = np.abs(img - med_init) >= 40

    # padatan noise
    is_extreme = (img == 0) | (img == 255)
    r_psmf = float(np.mean(candidates))
    r_ext = float(np.mean(is_extreme))
    r = max(r_psmf, r_ext)

    # ukur jendela deteksi & ambang T = 65 - 50r
    w_d = 3 if r <= 0.25 else 5
    T = max(15.0, 65.0 - 50.0 * r)

    # deteksi 3 iterasi
    img_detect = img.copy()
    noise_mask = np.zeros((rows, cols), dtype=bool)

    for _ in range(3):
        med_local = median_filter(img_detect, size=w_d, mode='reflect')
        new_noise = (np.abs(img_detect - med_local) >= T) & (~noise_mask)
        noise_mask |= new_noise
        # ganti piksel rusak pada salinan deteksi (sementara)
        img_detect[new_noise] = med_local[new_noise]

    # Modifikasi Deteksi: Pada kepadatan tinggi (r > 0.25), piksel ekstrem {0, 255}
    # yang tidak memiliki tepi alami seragam ikut ditandai noise agar tidak lolos
    if r > 0.25:
        # Cek apakah piksel ekstrem dikelilingi nilai yang sama persis (objek hitam/putih solid)
        same_min = (median_filter(img, size=3, mode='reflect') == 0) & (img == 0)
        same_max = (median_filter(img, size=3, mode='reflect') == 255) & (img == 255)
        solid_region = same_min | same_max
        noise_mask |= (is_extreme & (~solid_region))

    H = img.copy()
    healthy = ~noise_mask

    # Iterasi Progresif Standar dengan Jendela 3x3 (Vektorisasi Cepat)
    # Memulihkan piksel rusak secara bertahap dari pinggir klaster ke dalam
    while np.any(~healthy):
        H_pad = np.pad(H, 1, mode='reflect')
        healthy_pad = np.pad(healthy, 1, mode='constant', constant_values=False)

        # Kumpulkan 8 tetangga + pusat dalam jendela 3x3 -> shape (9, rows, cols)
        neighbors = []
        valid_flags = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                neighbors.append(H_pad[1 + dr:rows + 1 + dr, 1 + dc:cols + 1 + dc])
                valid_flags.append(healthy_pad[1 + dr:rows + 1 + dr, 1 + dc:cols + 1 + dc])

        neighbors = np.stack(neighbors, axis=0)
        valid_flags = np.stack(valid_flags, axis=0)

        # Masking piksel tidak sehat dengan NaN agar np.nanmedian hanya menghitung tetangga sehat
        masked_neighbors = np.where(valid_flags, neighbors, np.nan)
        valid_counts = np.sum(valid_flags, axis=0)

        # Target piksel yang masih rusak DAN punya minimal 1 tetangga sehat di jendela 3x3
        can_repair = (~healthy) & (valid_counts > 0)
        if not np.any(can_repair):
            break

        med_vals = np.nanmedian(masked_neighbors[:, can_repair], axis=0)
        H[can_repair] = med_vals
        healthy[can_repair] = True

    # Modifikasi Aturan Pengganti (Jendela Adaptif 5x5 + Fallback Kausal f_prev)
    # Dijalankan hanya untuk piksel rusak tersisa yang mengalami stagnasi di jendela 3x3
    if np.any(~healthy):
        H_pad5 = np.pad(H, 2, mode='reflect')
        healthy_pad5 = np.pad(healthy, 2, mode='constant', constant_values=False)

        neighbors5 = []
        valid_flags5 = []
        for dr in range(-2, 3):
            for dc in range(-2, 3):
                neighbors5.append(H_pad5[2 + dr:rows + 2 + dr, 2 + dc:cols + 2 + dc])
                valid_flags5.append(healthy_pad5[2 + dr:rows + 2 + dr, 2 + dc:cols + 2 + dc])

        neighbors5 = np.stack(neighbors5, axis=0)
        valid_flags5 = np.stack(valid_flags5, axis=0)
        masked_neighbors5 = np.where(valid_flags5, neighbors5, np.nan)
        valid_counts5 = np.sum(valid_flags5, axis=0)

        can_repair5 = (~healthy) & (valid_counts5 > 0)
        if np.any(can_repair5):
            med_vals5 = np.nanmedian(masked_neighbors5[:, can_repair5], axis=0)
            H[can_repair5] = med_vals5
            healthy[can_repair5] = True

    # Fallback Kausal DBA (f_prev) untuk klaster ekstrem (misal noise 90%)
    if np.any(~healthy):
        H_pad = np.pad(H, 1, mode='reflect')
        healthy_pad = np.pad(healthy, 1, mode='constant', constant_values=False)
        valid_all = H[healthy]
        f_prev = float(np.median(valid_all)) if valid_all.size > 0 else 128.0

        for r_idx, c_idx in np.argwhere(~healthy):
            pr, pc = r_idx + 1, c_idx + 1
            win_vals = H_pad[pr-1:pr+2, pc-1:pc+2]
            win_mask = healthy_pad[pr-1:pr+2, pc-1:pc+2]

            if np.any(win_mask):
                new_val = float(np.median(win_vals[win_mask]))
            else:
                new_val = f_prev

            H_pad[pr, pc] = new_val
            healthy_pad[pr, pc] = True
            f_prev = new_val

        H = H_pad[1:-1, 1:-1]

    return np.clip(np.round(H), 0, 255).astype(np.uint8)