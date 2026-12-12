"""
w6_h2_test.py
=============
W6: uji inferensial Hipotesis Kedua (tambahan pasca-bimbingan pra-sidang, 11 Des 2026).

H2: peningkatan akurasi global (-MAE) berkorelasi positif dengan pelebaran kesenjangan
antarkelompok. F6 pada JSON utama melaporkan korelasi Spearman parsial atas 25 konfigurasi
k x alpha yang dirata-rata lintas fold, secara deskriptif (konfigurasi tidak saling bebas).

W6 menghitung korelasi yang sama di dalam setiap fold, sehingga unit inferensinya adalah fold:
1. Per fold f: rho_f = korelasi Spearman parsial antara -MAE dan gap (gender, usia, pekerjaan)
   atas 25 konfigurasi k x alpha (jalur warm, encoding full, varian "-"), alpha dikontrol
   (src.analysis memakai rumus yang sama pada F6; Persamaan 2.29 buku).
2. z_f = arctanh(rho_f) (transformasi Fisher).
3. Uji t terkoreksi Nadeau-Bengio atas 5 nilai z_f (faktor 1/5 + 1/4, df = 4), koreksi Holm
   untuk 6 uji (2 model x 3 kesenjangan), memakai ulang src.analysis._nadeau_bengio.
4. Putusan (aturan W6): H2 didukung bila keenam uji signifikan dengan rho > 0; didukung sebagian
   bila sekurang-kurangnya satu uji signifikan dengan rho > 0 dan tidak ada yang signifikan
   dengan rho < 0; ditolak bila sekurang-kurangnya satu uji signifikan dengan rho < 0 dan tidak
   ada yang signifikan dengan rho > 0; tidak didukung bila tidak ada uji yang signifikan.

Tidak ada pelatihan. Sumber: analysis.table pada JSON utama (dibaca lewat recall.io_utils).
Jalankan dari folder OpsiC-v3: python -m recall.w6_h2_test
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from recall import io_utils as IO
from src import analysis as A
from src import config as C

GAPS = {"gap_gender": "gender", "gap_age_ref": "usia", "gap_occ": "pekerjaan"}
OUT_DIR = IO.OUT / "06_h2_test"
CLIP = 0.999999


def partial_spearman(x, y, z) -> float:
    """Korelasi Spearman parsial rho_xy.z (Persamaan 2.29): korelasi Pearson atas peringkat."""
    rx, ry, rz = (stats.rankdata(v) for v in (x, y, z))
    rxy = np.corrcoef(rx, ry)[0, 1]
    rxz = np.corrcoef(rx, rz)[0, 1]
    ryz = np.corrcoef(ry, rz)[0, 1]
    return float((rxy - rxz * ryz) / np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2)))


def _fold_frame(d: pd.DataFrame, model: str, fold: int) -> pd.DataFrame:
    s = d[(d.path == "warm") & (d.model == model) & (d.encoding == "full") &
          (d.variant == "-") & (d.seed == fold)]
    return s.sort_values(["k", "alpha"])


def _verdict(tests: dict) -> str:
    pos = [n for n, t in tests.items() if t["significant_holm"] and t["mean_rho"] > 0]
    neg = [n for n, t in tests.items() if t["significant_holm"] and t["mean_rho"] < 0]
    if len(pos) == len(tests):
        return "didukung"
    if pos and not neg:
        return "didukung sebagian"
    if neg and not pos:
        return "ditolak"
    if pos and neg:
        return "bukti campuran"
    return "tidak didukung"


def run() -> dict:
    IO.log("== W6 h2_test (korelasi Spearman parsial per fold, NB + Holm)")
    d = IO.table()
    names, per_seed, raw = [], {f: {} for f in C.SEEDS}, {}
    for model in C.MODELS:
        for gap in GAPS:
            name = f"{model}|{gap}"
            names.append(name)
            rhos = {}
            for f in C.SEEDS:
                s = _fold_frame(d, model, f)
                if len(s) != len(C.KS) * len(C.ALPHAS):
                    IO.issue("W6", f"{name} fold {f}: {len(s)} konfigurasi, harap 25")
                    continue
                rho = partial_spearman(-s["mae"].to_numpy(), s[gap].to_numpy(),
                                       s["alpha"].to_numpy())
                rhos[f] = rho
                per_seed[f][name] = {"mean": float(np.arctanh(np.clip(rho, -CLIP, CLIP)))}
            raw[name] = rhos
    nb = A._nadeau_bengio(per_seed, names)
    tests, rows = {}, []
    for name in names:
        rhos = raw[name]
        zs = [per_seed[f][name]["mean"] for f in sorted(rhos)]
        r = nb.get(name, {})
        mz = float(np.mean(zs))
        sig = r.get("p_holm") is not None and r["p_holm"] < C.SIG_LEVEL
        model, gap = name.split("|")
        f6 = IO.analysis()["h2"]["tests"].get(name, {}).get("partial_rho")
        tests[name] = {
            "rho_per_fold": [rhos[f] for f in sorted(rhos)], "z_per_fold": zs,
            "mean_z": mz, "mean_rho": float(np.tanh(mz)), "t": r.get("t"), "p": r.get("p"),
            "p_holm": r.get("p_holm"), "significant_holm": bool(sig),
            "n_folds_positive": int(sum(x > 0 for x in rhos.values())),
            "f6_rho_on_fold_means": f6}
        rows.append({"test": name, "model": model, "gap": gap, "attribute": GAPS[gap],
                     **{f"rho_fold{f}": rhos.get(f) for f in C.SEEDS},
                     "mean_rho": tests[name]["mean_rho"], "t": r.get("t"), "p": r.get("p"),
                     "p_holm": r.get("p_holm"), "significant_holm": bool(sig),
                     "f6_rho_on_fold_means": f6})
    verdict = _verdict(tests)
    out = {"family": "F6-fold (W6)", "n_tests": len(names),
           "scope": "jalur warm, encoding full, varian '-', 25 konfigurasi k x alpha per fold",
           "method": "rho Spearman parsial per fold (alpha dikontrol) -> Fisher z -> uji t "
                     "terkoreksi Nadeau-Bengio (1/5 + 1/4, df = 4) -> Holm 6 uji "
                     "(src.analysis._nadeau_bengio)",
           "decision_rule": "didukung: 6/6 signifikan rho > 0; didukung sebagian: >= 1 signifikan rho > 0 dan tidak ada signifikan rho < 0; ditolak: >= 1 signifikan rho < 0 dan tidak ada signifikan rho > 0; tidak didukung: tidak ada yang signifikan (Holm, alfa 0,05)",
           "added": "pasca-bimbingan pra-sidang 11 Des 2026 (deviasi ke-33)",
           "source_json_sha256": IO.main_json_sha(), "tests": tests, "verdict": verdict}
    IO.write_json(OUT_DIR / "h2_test.json", out)
    IO.write_csv(pd.DataFrame(rows), OUT_DIR / "h2_test.csv")
    IO.log(f"  W6: putusan H2 = {verdict}; signifikan setelah Holm: "
           f"{[n for n, t in tests.items() if t['significant_holm']]}")
    return out


if __name__ == "__main__":
    run()
