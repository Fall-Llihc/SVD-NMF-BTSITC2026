"""
w2_dp_test.py
=============
W2: keluarga F1-DeltaDP. Pada alpha = 0 dan k terpilih, apakah DP SVD berbeda dari DP NMF?
3 atribut (dp_g, dp_u, dp_o) x 2 jalur (warm "-", cold "default") = 6 uji.
d_f = DP_SVD,f - DP_NMF,f per fold; uji t terkoreksi Nadeau-Bengio dan Holm memakai ulang
src.analysis._nadeau_bengio (tidak ditulis ulang). IK 95% NB dari io_utils.nb_ci (faktor sama).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from recall import io_utils as IO
from src import analysis as A
from src import config as C

ATTRS = {"dp_g": "gender", "dp_u": "usia", "dp_o": "pekerjaan"}
PATHS = {"warm": "-", "cold": "default"}


def _series(d, path, sc, model, k, met):
    s = d[(d.path == path) & (d.scenario == sc) & (d.model == model) & (d.k == k) &
          (d.alpha == 0) & (d.encoding == "full") & (d.variant == "-")].set_index("seed")[met]
    return {int(f): float(v) for f, v in s.items()}


def run() -> dict:
    IO.log("== W2 dp_test (F1-DeltaDP)")
    d = IO.table()
    ksel = IO.k_selected()
    names, per_seed, raw = [], {f: {} for f in C.SEEDS}, {}
    for path, sc in PATHS.items():
        for met in ATTRS:
            name = f"{path}|{met}"
            names.append(name)
            svd = _series(d, path, sc, "SVD", ksel["SVD"], met)
            nmf = _series(d, path, sc, "NMF", ksel["NMF"], met)
            folds = sorted(set(svd) & set(nmf))
            if len(folds) < len(C.SEEDS):
                IO.issue("W2", f"{name}: hanya {len(folds)} fold tersedia")
            diff = {f: svd[f] - nmf[f] for f in folds}
            for f in folds:
                per_seed[f][name] = {"mean": diff[f]}
            raw[name] = (svd, nmf, diff, folds)
    nb = A._nadeau_bengio(per_seed, names)
    tests, rows = {}, []
    for name in names:
        svd, nmf, diff, folds = raw[name]
        dv = [diff[f] for f in folds]
        ci = IO.nb_ci(dv)
        r = nb.get(name, {})
        sig = r.get("p_holm") is not None and r["p_holm"] < C.SIG_LEVEL
        md = float(np.mean(dv))
        direction = ("SVD lebih timpang" if md > 0 else "NMF lebih timpang") if sig else "-"
        same = int(sum(np.sign(x) == np.sign(md) for x in dv)) if md != 0 else 0
        sv = [svd[f] for f in folds]; nv = [nmf[f] for f in folds]
        tests[name] = {
            "svd": {"per_fold": sv, "mean": float(np.mean(sv)), "sd": float(np.std(sv, ddof=1))},
            "nmf": {"per_fold": nv, "mean": float(np.mean(nv)), "sd": float(np.std(nv, ddof=1))},
            "folds": folds, "diff_per_fold": dv, "mean_diff": md, "sd_diff": ci["sd"],
            "ci95_nb": ci["ci95_nb"], "t": r.get("t"), "p": r.get("p"), "p_holm": r.get("p_holm"),
            "significant_holm": bool(sig), "direction": direction, "n_folds_same_sign": same}
        path, met = name.split("|")
        rows.append({"test": name, "path": path, "metric": met, "attribute": ATTRS[met],
                     "svd_mean": tests[name]["svd"]["mean"], "svd_sd": tests[name]["svd"]["sd"],
                     "nmf_mean": tests[name]["nmf"]["mean"], "nmf_sd": tests[name]["nmf"]["sd"],
                     "mean_diff": md, "sd_diff": ci["sd"], "ci95_lo": ci["ci95_nb"][0],
                     "ci95_hi": ci["ci95_nb"][1], "t": r.get("t"), "p": r.get("p"),
                     "p_holm": r.get("p_holm"), "significant_holm": bool(sig),
                     "direction": direction, "n_folds_same_sign": same,
                     **{f"diff_fold{f}": diff.get(f) for f in C.SEEDS}})
    summ = {"n_significant": int(sum(t["significant_holm"] for t in tests.values())),
            "svd_more_unequal": [n for n, t in tests.items() if t["direction"] == "SVD lebih timpang"],
            "nmf_more_unequal": [n for n, t in tests.items() if t["direction"] == "NMF lebih timpang"]}
    out = {"family": "F1-DeltaDP", "n_tests": len(names), "alpha_config": 0, "k_selected": ksel,
           "method": "Nadeau-Bengio corrected t-test atas 5 nilai per fold, faktor 1/5+1/4, df=4, "
                     "Holm per keluarga (src.analysis._nadeau_bengio)",
           "dp_definition": f"maks - min proporsi prediksi >= {C.DP_THRESHOLD} per kelompok, atas "
                            "baris rating uji (src.evaluation.dp_block)",
           "scenario": PATHS, "source_json_sha256": IO.main_json_sha(),
           "tests": tests, "summary": summ}
    IO.write_json(IO.DIRS["W2"] / "dp_test.json", out)
    IO.write_csv(pd.DataFrame(rows), IO.DIRS["W2"] / "dp_test.csv")
    IO.log(f"  W2: {summ['n_significant']}/6 signifikan setelah Holm; SVD lebih timpang: "
           f"{summ['svd_more_unequal']}; NMF lebih timpang: {summ['nmf_more_unequal']}")
    return out
