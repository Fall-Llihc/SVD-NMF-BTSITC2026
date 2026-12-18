"""
R-2  Uji sensitivitas fold 0 (menjawab R1.2: overlap tuning dengan data uji)
===========================================================================
Recall murni. Fakta yang diperiksa ulang di sini: tuning memakai validasi 10% dari bagian
LATIH fold 0, sehingga rating uji fold 0 (jalur pengguna lama) tidak pernah dipakai saat
tuning. Fold 0 = fold bersih; fold 1 sampai 4 = fold yang rating ujinya ikut di data tuning.

Keluaran deskriptif (n = 1 lawan 4 terlalu kecil untuk diuji):
  - nilai per fold SVD (k terpilih), NMF (k terpilih), baseline: MAE, RMSE, gap gender,
    usia, pekerjaan; selisih SVD - NMF; selisih model - baseline (RQ2); A(8) - A(0)
  - fold 0 terhadap rata-rata dan rentang fold 1-4, dan apakah fold 0 berada di dalam
    rentang [min, maks] fold 1-4
  - pemeriksaan bahwa n_fit + n_val tuning = jumlah rating latih fold 0 dan tidak ada
    rating uji fold 0 di data tuning
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from revisi_camready import common as CM

METRICS = ["mae", "rmse", "gap_gender", "gap_age_ref", "gap_occ"]


def _verify_split() -> dict:
    from src.data import FoldSplit
    ratings, users, _ = CM.load_data()
    tun = CM.load_tuning()
    sp = FoldSplit(ratings, users, 0, with_validation=True)
    key = lambda df: set(zip(df.userId.to_numpy(), df.movieId.to_numpy()))
    tune_keys = key(sp.fit_df) | key(sp.val_df)
    test0 = key(sp.test_df)
    n_overlap_test0 = len(tune_keys & test0)
    other = {}
    for f in CM.FOLDS[1:]:
        tf = key(FoldSplit(ratings, users, f).test_df)
        other[f] = {"n_test": len(tf), "n_in_tuning": len(tune_keys & tf)}
    cold_in = {}
    for f in CM.FOLDS:
        cu = FoldSplit(ratings, users, f).cold
        cold_in[f] = int(sp.fit_df.userId.isin(cu).any() or sp.val_df.userId.isin(cu).any())
    out = {"n_fit_json": tun["n_fit"], "n_val_json": tun["n_val"],
           "n_fit_recomputed": int(len(sp.fit_df)), "n_val_recomputed": int(len(sp.val_df)),
           "n_train_fold0": int(len(sp.train_df)),
           "n_test_fold0": int(len(sp.test_df)),
           "test_fold0_in_tuning": n_overlap_test0,
           "test_other_folds_in_tuning": other,
           "cold_fold_users_present_in_tuning": cold_in}
    out["fold0_clean_existing_user_path"] = bool(
        n_overlap_test0 == 0 and out["n_fit_recomputed"] == tun["n_fit"]
        and out["n_val_recomputed"] == tun["n_val"])
    if not out["fold0_clean_existing_user_path"]:
        CM.issue("R-2", f"fold 0 tidak terbukti bersih: {out}")
    return out


def _summ(vals: dict) -> dict:
    v0 = vals.get(0)
    rest = [vals[f] for f in CM.FOLDS[1:] if vals.get(f) is not None]
    if v0 is None or len(rest) < 2:
        return {"per_fold": vals}
    h = stats.t.ppf(0.975, len(rest) - 1) * np.std(rest, ddof=1) * np.sqrt(1 + 1 / len(rest))
    return {"per_fold": vals, "fold0": v0, "mean_f1_4": float(np.mean(rest)),
            "sd_f1_4": float(np.std(rest, ddof=1)), "min_f1_4": float(min(rest)),
            "max_f1_4": float(max(rest)), "fold0_minus_mean_f1_4": float(v0 - np.mean(rest)),
            "fold0_in_range_f1_4": bool(min(rest) <= v0 <= max(rest)),
            "z_fold0": float((v0 - np.mean(rest)) / np.std(rest, ddof=1))
            if np.std(rest, ddof=1) > 0 else None,
            # interval prediksi 95% satu pengamatan baru dari 4 fold (t, df = 3)
            "pi95_f1_4": [float(np.mean(rest) - h), float(np.mean(rest) + h)],
            "fold0_outside_pi95": bool(abs(v0 - np.mean(rest)) > h)}


def run() -> dict:
    CM.log("== R-2 sensitivitas fold 0")
    split = _verify_split()
    ks = CM.ksel()
    specs = {"SVD": CM.spec("warm", "SVD", ks["SVD"]), "NMF": CM.spec("warm", "NMF", ks["NMF"]),
             "baseline": CM.spec("warm", "baseline")}
    fu = {k: CM.folds_of(s) for k, s in specs.items()}
    level, rows = {}, []
    for name, d in fu.items():
        level[name] = {}
        for m in METRICS:
            vals = {f: d[f]["point"].get(m) for f in d}
            level[name][m] = _summ(vals)
            for f, v in vals.items():
                rows.append({"config": name, "metric": m, "fold": f, "value": v})
    diffs = {}
    for a, b in [("SVD", "NMF"), ("SVD", "baseline"), ("NMF", "baseline")]:
        for m in ["mae", "gap_gender", "gap_age_ref", "gap_occ"]:
            vals = {f: fu[a][f]["point"][m] - fu[b][f]["point"][m]
                    for f in CM.FOLDS if f in fu[a] and f in fu[b]}
            diffs[f"{a}-{b}|{m}"] = _summ(vals)
    amp = {}
    for model in ["SVD", "NMF"]:
        a8 = CM.folds_of(CM.spec("warm", model, ks[model], 8))
        a0 = fu[model]
        vals = {f: a8[f]["point"]["amp_gender"] - a0[f]["point"]["amp_gender"]
                for f in CM.FOLDS if f in a8 and f in a0}
        amp[f"{model}|A(8)-A(0)"] = _summ(vals)
    cold = {}
    for model in ["SVD", "NMF"]:
        d = CM.folds_of(CM.spec("cold", model, ks[model], 0))
        cold[model] = {m: _summ({f: d[f]["point"].get(m) for f in d})
                       for m in ["mae", "gap_gender"]}
    flags = [k for k, v in {**diffs, **amp}.items() if v.get("fold0_outside_pi95")]
    flags_range = [k for k, v in {**diffs, **amp}.items() if v.get("fold0_in_range_f1_4") is False]
    res = {"split_check": split, "levels_warm": level, "differences_warm": diffs,
           "amplification": amp, "cold_descriptive_no_clean_fold": cold,
           "fold0_outside_pi95": flags, "fold0_outside_range_f1_4": flags_range,
           "note": "Deskriptif. Di bawah pertukaran fold, peluang fold 0 berada di luar rentang "
                   "[min, maks] 4 fold lain adalah 2/5, sehingga penanda utama adalah interval "
                   "prediksi 95% (t, df = 3). Hyperparameter dikunci, jadi overlap hanya dapat "
                   "memengaruhi PEMILIHAN hp, bukan parameter model per fold. Jalur pengguna baru tidak punya fold bersih karena seluruh "
                   "pengguna muncul di data tuning (bagian latih fold 0 jalur pengguna lama)."}
    CM.write_json("R2/R2_fold0.json", res)
    CM.write_csv("R2/R2_per_fold_levels.csv", pd.DataFrame(rows))
    CM.write_csv("R2/R2_differences.csv", pd.DataFrame(
        [{"comparison": k, **{x: v.get(x) for x in ["fold0", "mean_f1_4", "sd_f1_4", "min_f1_4",
                                                     "max_f1_4", "fold0_minus_mean_f1_4",
                                                     "fold0_in_range_f1_4", "z_fold0",
                                                     "fold0_outside_pi95"]}}
         for k, v in {**diffs, **amp}.items()]))
    CM.log(f"  R-2 fold 0 bersih: {split['fold0_clean_existing_user_path']} | fold 0 di luar "
           f"PI95 fold 1-4: {flags or 'tidak ada'}")
    return res
