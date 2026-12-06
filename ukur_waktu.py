import os
import time
import inspect
import numpy as np
from PIL import Image

import src.smf as mod_smf
import src.dba as mod_dba
import src.psmf as mod_psmf

def get_filter_func(module, preferred_name):
    if hasattr(module, preferred_name):
        return getattr(module, preferred_name)
    for name, obj in inspect.getmembers(module, inspect.isfunction):
        if obj.__module__ == module.__name__ and len(inspect.signature(obj).parameters) == 1:
            return obj
    raise RuntimeError(f"Fungsi utama tidak ditemukan di {module.__name__}")

fn_smf = get_filter_func(mod_smf, "smf")
fn_dba = get_filter_func(mod_dba, "dba")
fn_psmf = get_filter_func(mod_psmf, "psmf")

IMAGES = [8, 12, 24, 31, 48]
NOISE_LEVELS = [10, 30, 50, 70, 90]
SEEDS = [42, 43, 44]
NOISY_DIR = "dataset/noisy"

methods = {"SMF": fn_smf, "DBA": fn_dba, "PSMF": fn_psmf}
times = {m: {lvl: [] for lvl in NOISE_LEVELS} for m in methods}

for img_id in IMAGES:
    for lvl in NOISE_LEVELS:
        for seed in SEEDS:
            path = os.path.join(NOISY_DIR, f"{img_id}_noise{lvl}_seed{seed}.png")
            noisy_img = np.array(Image.open(path).convert("L"), dtype=np.uint8)

            for m_name, fn in methods.items():
                t0 = time.perf_counter()
                res = fn(noisy_img)
                t1 = time.perf_counter()
                times[m_name][lvl].append(t1 - t0)

print("Noise | SMF (s) | DBA (s) | PSMF (s)")
print("-" * 40)
for lvl in NOISE_LEVELS:
    t_smf = np.mean(times["SMF"][lvl])
    t_dba = np.mean(times["DBA"][lvl])
    t_psmf = np.mean(times["PSMF"][lvl])
    print(f"{lvl:>4}% | {t_smf:>7.4f} | {t_dba:>7.4f} | {t_psmf:>8.4f}")