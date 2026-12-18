"""
T-1  Tuning SVD tanpa bias (SVDnb) dengan protokol yang sama persis
T-4  (opsional) Cek tuning per fold 1-4 untuk SVD dan NMF pada k terpilih
==================================================================
Protokol tuning paper (src/tuning.py): validasi 10% per pengguna dari bagian latih fold f
(seed C.BASE_SEED + 1), alpha = 0 (tanpa pseudo-item), kriteria MAE validasi saja, model
seed C.BASE_SEED, grid C.TUNING_GRID.

T-1: SVDnb, k = k terpilih SVD (20), fold 0, grid SVD (27 konfigurasi). Ditulis ke
     outputs/revisi_camready/T1/T1_tuning_svdnb.json. Hyperparameter terbaik dipakai T-2.
T-4: SVD (biased) dan NMF pada k terpilih, fold 1-4. Bila hyperparameter terbaik setiap fold
     SAMA dengan fold 0 (tuning.json), hasil jalur pengguna lama saat ini identik dengan
     nested tuning pada k terpilih (hp dan seed sama -> pelatihan identik). Bila berbeda,
     daftar sel alpha = 0 yang perlu dilatih ulang dilaporkan; TIDAK dilatih otomatis.
     Batas: pemilihan k tidak ikut dinested; jalur pengguna baru tidak dicakup.
"""
from __future__ import annotations

import time

import numpy as np

from revisi_camready import common as CM
from revisi_camready import svdnb as NB

C = CM.C


def _grid(model: str):
    g = list(C.TUNING_GRID[model])
    if CM.QUICK:   # uji alur saja
        g = [dict(h, n_epochs=min(h["n_epochs"], 5)) for h in g[:3]]
    return g


def tune(model: str, k: int, fold: int, biased: bool | None, log_prefix: str = "") -> dict:
    from src import data as D
    from src import features as F
    from src import models as MD
    ratings, users, _ = CM.load_data()
    sp = D.FoldSplit(ratings, users, fold, with_validation=True)
    ts = F.build_trainset(sp.fit_df, users, [], 0)
    val = sp.val_df
    rows = []
    for hp in _grid(model):
        params = MD.build_params(model, k, hp, C.BASE_SEED, biased)
        algo = MD.train_model(model, ts, params)
        est = MD.predict_ratings(algo, ts, val.userId.tolist(), val.movieId.tolist())
        mae = float(np.abs(val.rating.to_numpy() - est).mean())
        tm, tmu = MD.train_mae(algo, ts, sp.fit_df, seed=fold)
        rows.append({"model": model, "k": k, "fold": fold, **hp,
                     "biased": bool(getattr(algo, "biased", False)), "val_MAE": mae,
                     "train_mae_sample": tm, "train_mae_global_mean": tmu,
                     "diverged": bool(tm > tmu), "seconds": float(algo._train_seconds)})
        CM.log(f"  {log_prefix}{model} k={k} fold={fold} {hp} biased={rows[-1]['biased']} "
               f"-> MAE val {mae:.4f} ({algo._train_seconds:.0f} dtk)")
    ok = [r for r in rows if not r["diverged"]]
    if not ok:
        raise RuntimeError(f"semua konfigurasi divergen: {model} k={k} fold={fold}")
    ok.sort(key=lambda r: r["val_MAE"])
    keys = list(C.TUNING_GRID[model][0])
    best = {kk: ok[0][kk] for kk in keys}
    edges = []
    for kk, v in best.items():
        vals = sorted({g[kk] for g in C.TUNING_GRID[model]})
        if len(vals) > 1 and v in (vals[0], vals[-1]):
            edges.append(f"{kk}={v} ({'minimum' if v == vals[0] else 'maksimum'} grid)")
    return {"model": model, "k": k, "fold": fold, "rows": rows,
            "best": {"hp": best, "val_MAE": ok[0]["val_MAE"]},
            "second": {"hp": {kk: ok[1][kk] for kk in keys}, "val_MAE": ok[1]["val_MAE"]}
            if len(ok) > 1 else None,
            "best_minus_second": (ok[1]["val_MAE"] - ok[0]["val_MAE"]) if len(ok) > 1 else None,
            "grid_edges": edges, "n_fit": int(len(sp.fit_df)), "n_val": int(len(val)),
            "n_diverged": int(len(rows) - len(ok))}


def run_t1() -> dict:
    CM.log("== T-1 tuning SVD tanpa bias (fold 0, k terpilih SVD)")
    out_p = CM.OUT / "T1" / CM.SVDNB_TUNING
    if out_p.exists():
        CM.log(f"  T-1 sudah ada, dipakai ulang: {out_p}")
        import json
        return json.load(open(out_p, encoding="utf-8"))
    t0 = time.time()
    k = CM.ksel()["SVD"]
    with NB.unbiased_svd():
        res = tune("SVD", k, 0, False, "T-1 ")
    if any(r["biased"] for r in res["rows"]):
        raise RuntimeError("T-1: ada model yang masih biased=True")
    ref = CM.load_tuning()["best"]["SVD"][str(k)]
    res.update(variant="SVDnb", protocol="sama dengan src/tuning.py (fold 0, validasi 10%, "
               "alpha = 0, kriteria MAE validasi)",
               reference_biased_svd=ref, seconds_total=time.time() - t0,
               self_test_patch=NB.self_test(), quick=CM.QUICK)
    if CM.QUICK:
        res["warning"] = "QUICK: grid dan epoch dipangkas, hasil tidak untuk dilaporkan"
    CM.write_json(f"T1/{CM.SVDNB_TUNING}", res)
    CM.log(f"  T-1 terbaik {res['best']} (SVD biased: {ref}) | {res['seconds_total']:.0f} dtk")
    return res


def run_t4(folds=None) -> dict:
    CM.log("== T-4 cek tuning per fold (opsional)")
    folds = folds or CM.FOLDS[1:]
    ks = CM.ksel()
    tun = CM.load_tuning()
    out = {"folds": folds, "k_selected": ks, "per_model": {}, "quick": CM.QUICK}
    t0 = time.time()
    for model in ["SVD", "NMF"]:
        ref = tun["best"][model][str(ks[model])]["hp"]
        per = {}
        for f in folds:
            p = CM.OUT / "T4" / f"T4_{model}_k{ks[model]}_fold{f}.json"
            if p.exists():
                import json
                r = json.load(open(p, encoding="utf-8"))
            else:
                r = tune(model, ks[model], f, None, "T-4 ")
                CM.write_json(f"T4/{p.name}", r)
            same = all(abs(float(r["best"]["hp"][kk]) - float(v)) < 1e-12 for kk, v in ref.items())
            per[f] = {"best": r["best"], "second": r["second"], "same_as_fold0": same,
                      "best_minus_second": r["best_minus_second"]}
        retrain = [f"warm__{model}__k{ks[model]}__a0__s{f}" for f, v in per.items()
                   if not v["same_as_fold0"]]
        out["per_model"][model] = {"fold0_hp": ref, "per_fold": per,
                                   "all_same": all(v["same_as_fold0"] for v in per.values()),
                                   "cells_to_retrain_if_reported": retrain}
    out["seconds_total"] = time.time() - t0
    out["interpretation"] = {
        m: ("hasil jalur pengguna lama pada k terpilih identik dengan nested tuning"
            if v["all_same"] else "hp berbeda pada sebagian fold: laporkan sebagai sensitivitas")
        for m, v in out["per_model"].items()}
    CM.write_json("T4/T4_summary.json", out)
    CM.log(f"  T-4 {out['interpretation']} | {out['seconds_total']:.0f} dtk")
    return out
