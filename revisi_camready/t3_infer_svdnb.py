"""
T-3  Inferensi SVD tanpa bias (menjawab R1.1: suku bias tidak terkontrol)
========================================================================
Perbandingan (ditetapkan sebelum melihat hasil):
  C1  SVDnb k20  vs NMF k200   : suku bias disamakan (keduanya tanpa bias); kapasitas beda
  C2  SVDnb k20  vs NMF k20    : suku bias DAN kapasitas disamakan; sisa beda = tanda + optimizer
  C3  SVDnb k20  vs SVD k20    : efek suku bias di dalam SVD
Metrik: warm MAE + 3 gap (gabungan + NB), cold MAE + gap gender (gabungan + NB),
warm RMSE + P@10 (NB saja). Keluarga Holm: RQ1-bias (pooled, 18 uji) dan RQ1-bias-nbonly
(6 uji). Kesetaraan: NB 95% CI di dalam +-delta (gap: 10% gap terkecil; MAE: 0,005).
Juga baris Tabel I untuk SVDnb (nilai gabungan; RMSE dan P@10 rata-rata fold).
Tafsiran yang diizinkan: C2 menyisakan tanda dan optimizer yang tetap tidak terpisahkan.
"""
from __future__ import annotations

import pandas as pd

from revisi_camready import common as CM

COMPARISONS = {"C1_SVDnb_vs_NMFsel": ("NMF", None), "C2_SVDnb_vs_NMFk": ("NMF", "svdnb_k"),
               "C3_SVDnb_vs_SVDbiased": ("SVD", "svdnb_k")}


def run() -> dict:
    CM.log("== T-3 inferensi SVD tanpa bias")
    k = CM.svdnb_k()
    pooled_tests, nb_tests = {}, {}
    for cname, (other, kk) in COMPARISONS.items():
        k_other = k if kk == "svdnb_k" else CM.ksel()[other]
        for path, mets in [("warm", CM.PER_USER_METRICS), ("cold", ["mae", "gap_gender"])]:
            sa = CM.spec(path, "SVDnb", k, 0)
            sb = CM.spec(path, other, k_other, 0)
            for m in mets:
                t = CM.compare(sa, sb, m)
                t["equivalence"] = CM.equivalence(t, CM.gap_delta(sa, sb, m))
                pooled_tests[f"{cname}|{path}|{m}"] = t
        for m in ["rmse", "p10"]:
            nb_tests[f"{cname}|warm|{m}"] = CM.compare(CM.spec("warm", "SVDnb", k, 0),
                                                       CM.spec("warm", other, k_other, 0), m)
    fam = {"RQ1-bias": CM.finalize(pooled_tests, "RQ1-bias"),
           "RQ1-bias-nbonly": CM.finalize(nb_tests, "RQ1-bias-nbonly")}
    rows = []
    for path in ["warm", "cold"]:
        for model, kk in [("SVDnb", k), ("SVD", CM.ksel()["SVD"]), ("NMF", CM.ksel()["NMF"]),
                          ("NMF", k)]:
            sp = CM.spec(path, model, kk, 0)
            pr = CM.pool().pooled(sp)
            fu = CM.folds_of(sp)
            r = {"path": path, "model": model, "k": kk, "n_folds": len(fu)}
            if pr:
                r.update({m: pr[0][m] for m in CM.PER_USER_METRICS})
            r["rmse_fold_mean"] = CM._mean([u["point"].get("rmse") for u in fu.values()])
            r["p10_fold_mean"] = CM._mean([u["point"].get("p10") for u in fu.values()])
            r["train_seconds_fold_mean"] = CM._mean([u["point"].get("train_seconds") for u in fu.values()])
            rows.append(r)
    gaps_A = [n for n, t in fam["RQ1-bias"]["tests"].items()
              if t["metric"] in CM.GAPS and t["grade"] == "A"]
    res = {"k": k, "hp": CM.svdnb_hp(), "families": fam, "table_I_rows": rows,
           "gap_grade_A": gaps_A,
           "allowed_interpretation": "C2 menyamakan suku bias dan kapasitas; perbedaan yang "
                                     "tersisa (tanda dan optimizer) tidak dapat dipisahkan.",
           "quick": CM.QUICK}
    CM.write_json("T3/T3_svdnb_inference.json", res)
    CM.write_csv("T3/T3_tests.csv", pd.DataFrame(
        [CM.table_row(t) for f in fam.values() for t in f["tests"].values()]))
    CM.write_csv("T3/T3_table_I_rows.csv", pd.DataFrame(rows))
    CM.log(f"  T-3 gap tingkat A: {gaps_A or 'tidak ada'}")
    return res
