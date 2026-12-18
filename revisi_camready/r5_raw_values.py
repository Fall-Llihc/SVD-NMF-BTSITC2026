"""
R-5  Nilai mentah dan verifikasi angka paper (Tabel I, Tabel II, teks utama)
===========================================================================
Recall murni. Menghitung ulang setiap angka kunci paper dari cache dengan prosedur yang
sama (gabungan BBC-CV untuk estimasi titik, Nadeau-Bengio untuk CI), lalu membandingkannya
dengan angka tercetak pada pembulatan yang sama. Termasuk pemeriksaan selisih pembulatan
yang disebut R1: kolom Tabel I (gap usia SVD - baseline) vs baris Tabel II.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from revisi_camready import common as CM

# ---- angka tercetak paper (submisi 1571382622)
TABLE_I = {  # (path, model): {metric: (nilai, desimal)}
    ("warm", "SVD"): {"mae": (0.6700, 4), "gap_gender": (0.0349, 4), "gap_age_ref": (0.0650, 4),
                      "gap_occ": (0.0332, 4)},
    ("warm", "NMF"): {"mae": (0.6706, 4), "gap_gender": (0.0351, 4), "gap_age_ref": (0.0698, 4),
                      "gap_occ": (0.0343, 4)},
    ("warm", "baseline"): {"mae": (0.7193, 4), "gap_gender": (0.0283, 4),
                           "gap_age_ref": (0.0954, 4), "gap_occ": (0.0487, 4)},
    ("cold", "SVD"): {"mae": (0.7908, 4), "gap_gender": (0.0204, 4)},
    ("cold", "NMF"): {"mae": (0.8102, 4), "gap_gender": (0.0263, 4)},
    ("cold", "baseline"): {"mae": (0.7804, 4), "gap_gender": (0.0187, 4)},
}
TABLE_I_FOLDMEAN = {("SVD", "rmse"): (0.854, 3), ("NMF", "rmse"): (0.847, 3),
                    ("SVD", "p10"): (0.071, 3), ("NMF", "p10"): (0.104, 3)}

# Tabel II: id -> (deskripsi, spec a, spec b, metrik, (estimasi, lo, hi), desimal, mode)
# mode "pooled": estimasi = gabungan; mode "fold": estimasi = rata-rata selisih fold
# (catatan b Tabel II). CI selalu Nadeau-Bengio.
def _table_ii(ks):
    S, N = ks["SVD"], ks["NMF"]
    sp = CM.spec
    pa = CM.C.COLD_PRIMARY_SCENARIO
    return {
        "II-01": ("SVD vs bias-only, gap gender", sp("warm", "SVD", S), sp("warm", "baseline"),
                  "gap_gender", (0.0066, 0.0033, 0.0099), 4, "pooled"),
        "II-02": ("NMF vs bias-only, gap gender", sp("warm", "NMF", N), sp("warm", "baseline"),
                  "gap_gender", (0.0068, 0.0041, 0.0096), 4, "pooled"),
        "II-03": ("SVD vs bias-only, gap usia", sp("warm", "SVD", S), sp("warm", "baseline"),
                  "gap_age_ref", (-0.0303, -0.0343, -0.0266), 4, "pooled"),
        "II-04": ("NMF vs bias-only, gap usia", sp("warm", "NMF", N), sp("warm", "baseline"),
                  "gap_age_ref", (-0.0255, -0.0320, -0.0194), 4, "pooled"),
        "II-05": ("SVD full a8 vs a0, A(alpha)", sp("warm", "SVD", S, 8), sp("warm", "SVD", S, 0),
                  "amp_gender", (0.065, 0.055, 0.076), 3, "fold"),
        "II-06": ("NMF full a8 vs a0, A(alpha)", sp("warm", "NMF", N, 8), sp("warm", "NMF", N, 0),
                  "amp_gender", (0.107, 0.095, 0.118), 3, "fold"),
        "II-07": ("NMF full a8 vs a0, gap gender", sp("warm", "NMF", N, 8), sp("warm", "NMF", N, 0),
                  "gap_gender", (0.0066, 0.0048, 0.0084), 4, "pooled"),
        "II-08": ("member5 vs full a8, SVD warm MAE", sp("warm", "SVD", S, 8, "member5"),
                  sp("warm", "SVD", S, 8), "mae", (-0.0089, -0.0101, -0.0078), 4, "pooled"),
        "II-09": ("member5 vs full a8, NMF warm gap gender", sp("warm", "NMF", N, 8, "member5"),
                  sp("warm", "NMF", N, 8), "gap_gender", (-0.0075, -0.0087, -0.0062), 4, "pooled"),
        "II-10": ("member5 vs full a8, SVD cold MAE", sp("cold", "SVD", S, 8, "member5"),
                  sp("cold", "SVD", S, 8), "mae", (-0.0193, -0.0264, -0.0123), 4, "pooled"),
        "II-11": ("member5 vs full a8, NMF cold MAE", sp("cold", "NMF", N, 8, "member5"),
                  sp("cold", "NMF", N, 8), "mae", (-0.0149, -0.0188, -0.0112), 4, "pooled"),
        "II-12": ("NMF profil penuh vs Default a8, MAE", sp("cold", "NMF", N, 8, scenario=pa),
                  sp("cold", "NMF", N, 8, scenario="default"), "mae",
                  (-0.0129, -0.0147, -0.0113), 4, "pooled"),
        "II-13": ("NMF profil penuh vs Default a1, gap gender", sp("cold", "NMF", N, 1, scenario=pa),
                  sp("cold", "NMF", N, 1, scenario="default"), "gap_gender",
                  (0.0378, 0.0272, 0.0436), 4, "pooled"),
        "II-14": ("NMF profil penuh vs Default a8, gap gender", sp("cold", "NMF", N, 8, scenario=pa),
                  sp("cold", "NMF", N, 8, scenario="default"), "gap_gender",
                  (0.0267, 0.0150, 0.0337), 4, "pooled"),
        "II-15": ("dengan vs tanpa pekerjaan a8, SVD MAE", sp("warm", "SVD", S, 8),
                  sp("warm", "SVD", S, 8, variant="gu"), "mae", (0.0060, 0.0047, 0.0073), 4, "pooled"),
        "II-16": ("dengan vs tanpa pekerjaan a8, NMF MAE", sp("warm", "NMF", N, 8),
                  sp("warm", "NMF", N, 8, variant="gu"), "mae", (0.0067, 0.0062, 0.0071), 4, "pooled"),
    }


def _ok(val, printed, nd):
    if val is None:
        return None
    return bool(abs(val - printed) <= 0.5 * 10 ** (-nd) + 1e-12)


def _check(label_, val, printed, nd, out):
    ok = _ok(val, printed, nd)
    out.append({"item": label_, "printed": printed, "decimals": nd, "recall": val,
                "recall_rounded": None if val is None else round(val, nd), "match": ok})
    if ok is False:
        CM.issue("R-5", f"{label_}: tercetak {printed}, recall {val}")


def run() -> dict:
    CM.log("== R-5 nilai mentah dan verifikasi angka paper")
    ks = CM.ksel()
    checks, raw = [], {}
    # ---- Tabel I
    for (path, model), mets in TABLE_I.items():
        sp = CM.spec(path, model, None if model == "baseline" else ks[model], 0)
        pr = CM.pool().pooled(sp)
        raw[f"TableI|{path}|{model}"] = pr[0] if pr else None
        for m, (v, nd) in mets.items():
            _check(f"Tabel I {path} {model} {m}", pr[0][m] if pr else None, v, nd, checks)
    for (model, m), (v, nd) in TABLE_I_FOLDMEAN.items():
        fu = CM.folds_of(CM.spec("warm", model, ks[model], 0))
        val = CM._mean([u["point"].get(m) for u in fu.values()])
        raw[f"TableI|foldmean|{model}|{m}"] = val
        _check(f"Tabel I catatan {model} {m} (rata-rata fold)", val, v, nd, checks)
    # ---- Tabel II
    t2 = {}
    for tid, (desc, sa, sb, met, (e, lo, hi), nd, mode) in _table_ii(ks).items():
        t = CM.compare(sa, sb, met)
        est = (t["pooled"] or {}).get("est") if mode == "pooled" else (t["nb"] or {}).get("mean")
        ci = (t["nb"] or {}).get("ci95") or [None, None]
        t2[tid] = {"desc": desc, "mode": mode, "estimate": est, "nb_mean": (t["nb"] or {}).get("mean"),
                   "nb_ci95": ci, "pooled": t["pooled"], "per_fold": t["per_fold"]}
        _check(f"Tabel II {tid} estimasi ({desc})", est, e, nd, checks)
        _check(f"Tabel II {tid} CI bawah", ci[0], lo, nd, checks)
        _check(f"Tabel II {tid} CI atas", ci[1], hi, nd, checks)
    # ---- selisih pembulatan R1: kolom Tabel I vs Tabel II (gap usia, gap gender)
    rounding = {}
    for model, tid, met in [("SVD", "II-03", "gap_age_ref"), ("NMF", "II-04", "gap_age_ref"),
                            ("SVD", "II-01", "gap_gender"), ("NMF", "II-02", "gap_gender")]:
        a = TABLE_I[("warm", model)][met][0]
        b = TABLE_I[("warm", "baseline")][met][0]
        col = round(a - b, 4)
        printed = _table_ii(ks)[tid][4][0]
        rounding[f"{model}|{met}"] = {
            "table_I_column_difference": col, "table_II_printed": printed,
            "pooled_unrounded": t2[tid]["estimate"],
            "consistent": bool(abs(col - printed) < 1e-9)}
    # ---- angka teks
    text = {}
    a0 = {m: CM.spec("cold", m, ks[m], 0) for m in ["SVD", "NMF"]}
    t = CM.compare(a0["SVD"], a0["NMF"], "mae")
    text["IV.A cold MAE SVD-NMF"] = {"pooled": t["pooled"], "nb": t["nb"]}
    # teks IV.A melaporkan selisih "over the five folds" = rata-rata NB, bukan estimasi gabungan
    _check("IV.A cold MAE SVD-NMF (rata-rata fold)", (t["nb"] or {}).get("mean"), -0.0194, 4, checks)
    _check("IV.A cold MAE SVD-NMF CI bawah", ((t["nb"] or {}).get("ci95") or [None])[0], -0.0251, 4, checks)
    _check("IV.A cold MAE SVD-NMF CI atas", ((t["nb"] or {}).get("ci95") or [None, None])[1], -0.0136, 4, checks)
    rng = {}
    for model in ["SVD", "NMF"]:
        for enc in ["member5", "membermean"]:
            vals = {}
            for a in [1, 2, 4, 8]:
                pm = CM.pool().pooled(CM.spec("cold", model, ks[model], a, enc))
                pf = CM.pool().pooled(CM.spec("cold", model, ks[model], a, "full"))
                if pm and pf:
                    vals[a] = pm[0]["mae"] - pf[0]["mae"]
            rng[f"{model}|{enc}"] = {"per_alpha": vals,
                                     "range_reduction": [-max(vals.values()), -min(vals.values())]
                                     if vals else None}
    text["IV.D member-only vs full, cold MAE"] = rng
    for model, (lo, hi) in {"SVD": (0.018, 0.028), "NMF": (0.015, 0.021)}.items():
        r = rng[f"{model}|member5"]["range_reduction"]
        _check(f"IV.D {model} member5 penurunan MAE min", r[0] if r else None, lo, 3, checks)
        _check(f"IV.D {model} member5 penurunan MAE maks", r[1] if r else None, hi, 3, checks)
    lvl = {}
    for model in ["SVD", "NMF"]:
        for enc, a in [("full", 1), ("member5", 8)]:
            fu = CM.folds_of(CM.spec("warm", model, ks[model], a, enc))
            lvl[f"{model}|{enc}|a{a}"] = {
                "A_alpha": CM._mean([u["point"].get("amp_gender") for u in fu.values()]),
                "median_w_u": CM._mean([u["point"].get("w_median_w") for u in fu.values()]),
                "cos_F_M": CM._mean([u["point"].get("cos_F_M") for u in fu.values()])}
    text["IV.C levels"] = lvl
    for key_, printed, nd in [("SVD|full|a1", 0.046, 3), ("NMF|full|a1", 0.078, 3),
                              ("SVD|member5|a8", -0.005, 3), ("NMF|member5|a8", 0.0005, 4)]:
        _check(f"IV.C A(alpha) {key_}", lvl[key_]["A_alpha"], printed, nd, checks)
    _check("IV.C median w_u full a1", lvl["SVD|full|a1"]["median_w_u"], 0.15, 2, checks)
    _check("IV.C median w_u member5 a8", lvl["SVD|member5|a8"]["median_w_u"], 0.24, 2, checks)
    _check("IV.C cos SVD full a1", lvl["SVD|full|a1"]["cos_F_M"], -0.95, 2, checks)
    _check("IV.C cos SVD member5 a8", lvl["SVD|member5|a8"]["cos_F_M"], 0.97, 2, checks)

    n_bad = sum(1 for c in checks if c["match"] is False)
    n_na = sum(1 for c in checks if c["match"] is None)
    res = {"checks": checks, "n_checks": len(checks), "n_mismatch": n_bad, "n_not_available": n_na,
           "rounding_table_I_vs_II": rounding, "table_II_recomputed": t2, "raw": raw, "text": text}
    CM.write_json("R5/R5_raw_values.json", res)
    CM.write_csv("R5/R5_checks.csv", pd.DataFrame(checks))
    CM.log(f"  R-5 {len(checks)} butir, tidak cocok {n_bad}, tidak tersedia {n_na}; "
           f"pembulatan Tabel I vs II konsisten: "
           f"{ {k: v['consistent'] for k, v in rounding.items()} }")
    return res
