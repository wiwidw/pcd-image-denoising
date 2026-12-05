import numpy as np
from scipy.ndimage import median_filter

def psmf_modified(noisy_img: np.ndarray) -> np.ndarray:
    """
    Progressive Switching Median Filter dengan Modifikasi Aturan Pengganti Piksel (Hybrid PSMF-DBA).
    """
    img = noisy_img.astype(np.float64)
    rows, cols = img.shape

    med_init = median_filter(img, size=3, mode='reflect')
    candidates = np.abs(img - med_init) >= 40

    # padatan noise
    r = np.mean(candidates)

    # ukur jendela deteksi & ambang T = 65 - 50r
    w_d = 3 if r <= 0.25 else 5
    T = 65.0 - 50.0 * r

    # deteksi 3 iterasi
    img_detect = img.copy()
    noise_mask = np.zeros((rows, cols), dtype=bool)

    for _ in range(3):
        med_local = median_filter(img_detect, size=w_d, mode='reflect')
        new_noise = (np.abs(img_detect - med_local) >= T) & (~noise_mask)
        noise_mask |= new_noise
        # ganti piksel rusak pada salinan deteksi (sementara)
        img_detect[new_noise] = med_local[new_noise]

    H = img.copy()
    # padding (1 piksel) di sekeliling citra untuk memudahkan akses jendela 3x3
    H_pad = np.pad(H, pad_width=1, mode='reflect')
    # mask: True jika piksel bersih / sudah dipulihkan; padding luar ditandai False
    healthy_pad = np.pad(~noise_mask, pad_width=1, mode='constant', constant_values=False)

    remaining_noise = noise_mask.copy()
    valid_pixels = H[~noise_mask]
    f_prev = float(np.median(valid_pixels)) if valid_pixels.size > 0 else 128.0

    max_iter = 15
    for _ in range(max_iter):
        noise_coords = np.argwhere(remaining_noise)
        if len(noise_coords) == 0:
            break

        healthy_snapshot = healthy_pad.copy()
        repaired_in_pass = []

        for r_idx, c_idx in noise_coords:
            pr, pc = r_idx + 1, c_idx + 1  # kordinat pada array ber-padding

            # ambil jendela 3x3 di sekitar piksel rusak
            win_vals = H_pad[pr-1:pr+2, pc-1:pc+2]
            win_healthy = healthy_snapshot[pr-1:pr+2, pc-1:pc+2]

            healthy_neighbors = win_vals[win_healthy]

            if healthy_neighbors.size > 0:
                new_val = float(np.median(healthy_neighbors))
                H_pad[pr, pc] = new_val
                f_prev = new_val
                repaired_in_pass.append((r_idx, c_idx, pr, pc))
            else:
                # MODIFIKASI: Jika tidak ada tetangga sehat (noise padat 70%-90%),
                # periksa apakah ada tetangga yang BARU saja dipulihkan di iterasi berjalan (kausal)
                causal_healthy = win_vals[healthy_pad[pr-1:pr+2, pc-1:pc+2]]
                if causal_healthy.size > 0:
                    new_val = float(np.median(causal_healthy))
                else:
                    new_val = f_prev

                H_pad[pr, pc] = new_val
                f_prev = new_val
                repaired_in_pass.append((r_idx, c_idx, pr, pc))

        if not repaired_in_pass:
            break

        # updet peta penanda sehat dan sisa noise untuk loop berikutnya
        for r_idx, c_idx, pr, pc in repaired_in_pass:
            remaining_noise[r_idx, c_idx] = False
            healthy_pad[pr, pc] = True

    H_out = np.clip(np.round(H_pad[1:-1, 1:-1]), 0, 255).astype(np.uint8)
    return H_out