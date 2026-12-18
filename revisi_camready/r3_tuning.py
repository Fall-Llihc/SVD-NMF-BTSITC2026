"""
R-3  Kelandaian optimum tuning (menjawab R1.2)
=============================================
Recall murni dari outputs/cache_v3.3/tuning.json. Per model per k: tiga konfigurasi
teratas, selisih terbaik vs kedua (MAE validasi), parameter di batas grid, dan diagnostik
k = 300. Bila selisih terbaik vs kedua jauh di bawah toleransi MAE 0,005, bias seleksi dari
pemilihan hyperparameter kecil (penilaian, bukan uji).
"""
from __future__ import annotations

import pandas as pd

from revisi_camready import common as CM


def run() -> dict:
    CM.log("== R-3 kelandaian tuning")
    tun = CM.load_tuning()
    rows = pd.DataFrame(tun["rows"])
    ks = CM.ksel()
    per = {}
    for (m, k), g in rows.groupby(["model", "k"]):
        g = g.sort_values("val_MAE")
        hp_cols = [c for c in ["reg_all", "lr_all", "n_epochs", "reg_pu", "reg_qi"]
                   if c in g and g[c].notna().any()]
        top = g.head(3)[hp_cols + ["val_MAE", "seconds"]].to_dict(orient="records")
        per[f"{m}|k{int(k)}"] = {
            "model": m, "k": int(k), "selected": int(k) == ks[m], "n_configs": int(len(g)),
            "top3": top, "best_minus_second": float(g.val_MAE.iloc[1] - g.val_MAE.iloc[0]),
            "best_minus_worst": float(g.val_MAE.iloc[-1] - g.val_MAE.iloc[0]),
            "grid_edges": tun["grid_edges"].get(f"{m}|k{int(k)}"),
            "grid_seconds_total": float(g.seconds.sum())}
    sel = {m: per[f"{m}|k{ks[m]}"] for m in ks}
    res = {"criterion": tun["criterion"], "n_fit": tun["n_fit"], "n_val": tun["n_val"],
           "k_selected": ks, "selected": sel, "per_model_k": per,
           "diagnostic_k300": {m: tun["grid_edges"].get(f"{m}|diagnostik_k300") for m in ks},
           "mae_tolerance": CM.MAE_TOL,
           "assessment": {m: ("landai" if v["best_minus_second"] < CM.MAE_TOL / 5 else "periksa")
                          for m, v in sel.items()}}
    CM.write_json("R3/R3_tuning.json", res)
    CM.write_csv("R3/R3_tuning_summary.csv", pd.DataFrame(
        [{k: v for k, v in d.items() if k not in ("top3", "grid_edges")} for d in per.values()]))
    CM.log("  R-3 " + " | ".join(f"{m}: terbaik-kedua {v['best_minus_second']:.5f}"
                                 for m, v in sel.items()))
    return res
