# PCD Image Denoising

An image denoising project developed as the final project for the **Pengolahan Citra Digital (PCD)** course. 

This project focuses on reducing noise from digital images while preserving important image details and visual quality.

---

## 📌 Overview

Image noise is unwanted variation in image intensity or color that can occur during image acquisition, transmission, or processing. 

In this project, we explore image denoising techniques to reduce noise while maintaining important details such as edges and textures.

---

## 🛠️ Technologies

This project is developed using:

- **Python**
- **OpenCV**
- **NumPy**
- **Matplotlib**
- **[other libraries if used]**

---

## 🔬 Methods

The denoising methods implemented in this project include:

### 1. Median Filter 3x3

[Brief explanation of the method.]

### 2. Decision-Based Algoritm (DBA)

[Brief explanation of the method.]

### 3. Progressive Switching Median Filter (PSMF)

[Brief explanation of the method.]

### 4. Modification of ...

[Brief explanation of the method.]

> The methods will be evaluated based on their ability to reduce noise while preserving important image details.

---

## 🖼️ Dataset

The dataset used in this project consists of:

- **Dataset:** [Dataset name]
- **Source:** [Dataset source]
- **Number of images:** [Number]
- **Image format:** [JPG / PNG / etc.]
- **Image resolution:** [Resolution, if applicable]

The images are processed with salt and paper noise for the denoising experiments.

## 📊 Evaluation

The performance of the denoising methods is evaluated using image quality metrics such as:

- **PSNR (Peak Signal-to-Noise Ratio)**
- **SSIM (Structural Similarity Index Measure)**

The results of each method are compared based on the obtained image quality metrics.

---

## 📷 Results

### Original Image

[Insert original image here]

### Noisy Image

[Insert noisy image here]

### Denoised Image

[Insert denoised image here]

### Comparison

[Insert comparison image / visualization here]

Further results and comparisons can be found in the ``results/`` directory.

---

## 📁 Project Structure

```text
pcd-image-denoising/ 
│
├── dataset/
│   ├── original/                # 5 citra grayscale 512x512
│   └── noisy/                   # hasil dari noise.py
│
├── src/
│   ├── noise.py                 # tambah salt-and-pepper (dengan seed)
│   ├── metrics.py               # MSE, PSNR, SSIM, timer
│   ├── smf_3x3.py               # Metode 0 (M0)
│   ├── dba.py                   # Metode 1 (M1)
│   ├── psmf.py                  # Metode 2 (M2)
│   ├── modification.py          # Metode 3 (M3)
│   ├── main.py                  # loop semua kondisi, simpan CSV
│   └── plot.py                  # tabel dan grafik dari CSV
│
├── results/
│   ├── images/                  # citra hasil (noise 10%, 30%, 50%, 70%, 90%)
│   ├── metrics/                 # results.csv
│   └── figures/                 # grafik PSNR, grafik waktu, perbandingan visual
│
├── notebooks/
│   └── experiments.ipynb        # uji coba dan validasi tiap metode
│
├── README.md
├── requirements.txt
└── .gitignore
```

---


## 👥 Team

This project was developed by:

| Name | NIM | Class |
|---|---|---|
| [Azzaral Aswad Asshiddiqy](https://github.com/C371) | L0124090 | C |
| [Nehemia Karunia Dewa Ndaru](https://github.com/username) | L0124114 | C |
| [Rifa Arya Purbadi](https://github.com/rifaaryapurbadi) | L0124118 | C |
| [Wiwid Widyaningsih](https://github.com/wiwidw) | L0124123 | C |

### Course

**Pengolahan Citra Digital (PCD)**

Program Studi Informatika | Fakultas Teknologi Informasi dan Sains Data | Universitas Sebelas Maret

Tahun 2026

---

## 📚 References

Selected references used as the main references for this project:

1. [Reference / Paper / Book]
2. [Reference / Paper / Book]
3. [Reference / Documentation]

---

## 📄 License

This project was developed for educational purposes as part of the final project for the Pengolahan Citra Digital course.
