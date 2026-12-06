# Comparative Analysis of Median Filter, Decision-Based Algorithm, and Progressive Switching Median Filter for Images Contaminated with High-Density Impulsive Noise, Incorporating Modified Pixel-Replacement Rules

Repositori ini berisi implementasi kode, dataset uji, skrip evaluasi metrik, visualisasi perbandingan, dan rekapitulasi hasil eksperimen untuk penelitian *image denoising* dalam mereduksi *salt-and-pepper noise* (impulse noise) berkepadatan tinggi pada citra *grayscale* 8-bit[cite: 13, 14].

---

## Anggota Kelompok
**Fakultas Teknologi Informasi dan Sains Data — Universitas Sebelas Maret**
* **Azzaral Aswad Asshiddiqy** (`azzaralaswad@student.uns.ac.id`)
* **Wiwid Widyaningsih** (`wwdw.05@student.uns.ac.id`)
* **Rifa Arya Purbadi** (`rifaaryapurbadi@student.uns.ac.id`)
* **Nehemia Karunia Dewa Ndaru** (`nehemiakarunia@student.uns.ac.id`)

---

## Metode yang Diimplementasikan

1. **Standard Median Filter (`SMF` 3×3)** — `src/smf.py`  
   Filter spasial non-linier *baseline* yang mengganti setiap piksel citra dengan nilai median dari jendela lokal 3×3 tanpa pemilahan piksel bersih maupun rusak[cite: 13, 14].
2. **Decision-Based Algorithm (`DBA`)** — `src/dba.py`  
   Filter berbasis keputusan (*Srinivasan & Ebenezer, 2007*) yang mempertahankan piksel normal ($0 < g(x,y) < 255$) dan hanya memulihkan piksel ekstrem ($\{0, 255\}$) menggunakan median jendela 3×3 atau nilai piksel terproses sebelumnya ($f_{\text{prev}}$)[cite: 13, 14].
3. **Progressive Switching Median Filter (`PSMF`)** — `src/psmf.py`  
   Filter iteratif (*Wang & Zhang, 1999*) dengan skema *switching* berbasis estimasi kepadatan noise ($r$), ambang adaptif $T = 65 - 50r$, deteksi tiga putaran, dan pemulihan bertahap menggunakan tetangga sehat[cite: 13, 14].
4. **Modified PSMF (`Hybrid PSMF-DBA`)** — `src/psmf_modified.py`  
   Metode usulan yang mengintegrasikan:
   * **Impulse-Aware Detection:** Memperhitungkan proporsi intensitas ekstrem $\{0, 255\}$ ($r = \max(r_{\text{PSMF}}, r_{\text{ext}})$) serta menandai piksel ekstrem di luar area homogen solid saat $r > 0{,}25$.
   * **Pemulihan Progresif Multijendela ($3\times 3 \rightarrow 5\times 5 \rightarrow 7\times 7$):** Mengatasi stagnasi klaster noise padat dengan memperluas jendela pencarian tetangga sehat secara bertahap[cite: 14].
   * **Fallback Kausal Berbasis DBA:** Memulihkan piksel rusak terisolasi menggunakan rata-rata tetangga terproses atau propagasi $f_{\text{prev}}$[cite: 14].

---

## Struktur Repositori

```text
pcd-image-denoising/
├── dataset/
│   ├── original/               # 5 citra referensi grayscale 512×512 (8, 12, 24, 31, 48.gif)
│   └── noisy/                  # 75 citra terkontaminasi salt-and-pepper noise (10%–90%, seed 42–44)
├── src/
│   ├── smf.py                  # Implementasi Standard Median Filter 3×3
│   ├── dba.py                  # Implementasi Decision-Based Algorithm
│   ├── psmf.py                 # Implementasi Progressive Switching Median Filter
│   ├── psmf_modified.py        # Implementasi Modified PSMF (Hybrid PSMF-DBA)
│   └── metrics.py              # Modul perhitungan MSE, PSNR, dan SSIM
├── results/
│   ├── smf/                    # 75 citra hasil restorasi SMF
│   ├── dba/                    # 75 citra hasil restorasi DBA
│   ├── images/                 # 75 citra hasil restorasi PSMF standar
│   ├── psmf_modified/          # 75 citra hasil restorasi Modified PSMF
│   ├── figures/                # Gambar perbandingan visual per citra uji (perbandingan_visual_*.png)
│   └── metrics/                # Rekapitulasi metrik dalam format CSV (hasil_semua.csv, rata_rata.csv)
├── uji_smf.py                  # Skrip pengujian SMF
├── uji_dba.py                  # Skrip pengujian DBA
├── uji_psmf.py                 # Skrip pengujian PSMF standar
├── uji_psmf_modified.py        # Skrip pengujian batch Modified PSMF
├── uji_metrics.py              # Skrip evaluasi MSE, PSNR, dan SSIM untuk seluruh metode
├── perbandingan_visual.py      # Skrip pembuatan gambar perbandingan visual side-by-side
├── ukur_waktu.py               # Skrip pengukuran waktu komputasi seragam
└── README.md
```[cite: 13]

---

## Konfigurasi & Lingkungan Pengujian

* **Dataset Uji:** 5 citra standar *grayscale* 8-bit ukuran $512 \times 512$ piksel (`8.gif`, `12.gif`, `24.gif`, `31.gif`, `48.gif`) dari *University of Granada CVG*[cite: 14].
* **Skenario Pengujian:** 5 tingkat kepadatan *salt-and-pepper noise* (`10%`, `30%`, `50%`, `70%`, `90%`) $\times$ 3 *random seed* (`42`, `43`, `44`) = **75 citra uji per metode** (300 percobaan restorasi total)[cite: 14].
* **Spesifikasi Perangkat Pengujian Resmi:** Apple MacBook Air (Apple M1, RAM 8 GB, macOS Sonoma 14.5)[cite: 14].
* **Dependensi Python (Python 3.14.10):**
  * `numpy` (2.5.5)
  * `scipy` (1.18.1)
  * `scikit-image` (0.26.0)
  * `pillow` (13.0.0)[cite: 14]

---

## Cara Menjalankan

1. **Kloning repositori dan masuk ke direktori proyek:**
   ```bash
   git clone [https://github.com/wiwidw/pcd-image-denoising.git](https://github.com/wiwidw/pcd-image-denoising.git)
   cd pcd-image-denoising