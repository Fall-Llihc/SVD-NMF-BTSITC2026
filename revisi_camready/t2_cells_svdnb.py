"""
T-2  Sel SVD tanpa bias (SVDnb), alpha = 0, kedua jalur, 5 fold
==============================================================
Memakai fungsi evaluasi asli (src.evaluation.warm_cell / cold_cell, SeedContext) sehingga
metrik, bobot bootstrap per fold, dan format pkl sama dengan cache v3.3. Perbedaan hanya:
biased=False (lihat svdnb.py) dan hyperparameter dari T-1.

Keluaran: outputs/cache_revisi/{warm,cold}__SVDnb__k{k}__a0__s{f}__full__h{hash}.pkl
(hash = sidik hp T-1 + biased=False). Sel yang sudah ada dilewati (bisa dilanjutkan).
Validasi per sel: params.biased == False, tidak divergen, jumlah pengguna per_user benar.
"""
from __future__ import annotations

import pickle
import time

from revisi_camready import common as CM
from revisi_camready import svdnb as NB

C = CM.C


def _save(obj, p):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".pkl.tmp")
    with open(tmp, "wb") as fh:
        pickle.dump(obj, fh, protocol=4)
    tmp.replace(p)


def run(folds=None, paths=("warm", "cold")) -> dict:
    from src import evaluation as EV
    CM.log("== T-2 sel SVD tanpa bias")
    folds = folds if folds is not None else CM.FOLDS
    hp = CM.svdnb_hp()
    k = CM.svdnb_k()
    if CM.QUICK:
        hp = dict(hp, n_epochs=min(hp["n_epochs"], 5))
    ratings, users, movies = CM.load_data()
    done, skipped, checks = 0, 0, []
    t0 = time.time()
    with NB.unbiased_svd():
        for f in folds:
            todo = [p for p in paths if not CM.cell_path(p, "SVDnb", k, 0, f).exists()]
            skipped += len(paths) - len(todo)
            if not todo:
                continue
            tc = time.time()
            ctx = EV.SeedContext(ratings, users, movies, f)
            CM.log(f"  [fold {f}] konteks siap ({time.time() - tc:.0f} dtk)")
            for p in todo:
                ts_ = time.time()
                if p == "warm":
                    res = EV.warm_cell(ctx, "SVD", k, 0, hp, "full", False, False)
                    params = res["extra"]["params"]
                    pt = res["point"]
                    n_units = len(res["extra"]["per_user"]["ae"])
                    exp_units = len(ctx.warm_units)
                else:
                    res = EV.cold_cell(ctx, "SVD", k, 0, hp, "full")
                    params = res["meta"]["params"]
                    pt = res["scenarios"]["default"]["point"]
                    n_units = len(res["scenarios"]["default"]["extra"]["per_user"]["ae"])
                    exp_units = len(ctx.cold_units)
                sec = time.time() - ts_
                res["key"] = dict(path=p, model="SVDnb", k=k, alpha=0, seed=f, encoding="full",
                                  variant=None, seconds=sec, hp=hp, biased=False,
                                  hp_hash=CM.hp_hash({**CM.svdnb_hp(), "biased": False}),
                                  quick=CM.QUICK)
                chk = {"path": p, "fold": f, "biased_false": params.get("biased") is False,
                       "not_diverged": not pt.get("diverged"),
                       "units_ok": n_units == exp_units, "mae": pt["mae"],
                       "gap_gender": pt["gap_gender"], "seconds": sec}
                checks.append(chk)
                if not (chk["biased_false"] and chk["not_diverged"] and chk["units_ok"]):
                    CM.issue("T-2", f"sel {p} fold {f} gagal validasi: {chk}")
                    _save(res, CM.cell_path(p, "SVDnb", k, 0, f).with_suffix(".failed"))
                    continue
                _save(res, CM.cell_path(p, "SVDnb", k, 0, f))
                done += 1
                CM.log(f"  {p:4s} SVDnb k={k} fold {f} | MAE {pt['mae']:.4f} "
                       f"gapG {pt['gap_gender']:.4f} gapU {pt['gap_age_ref']:.4f} | {sec:.0f} dtk")
    out = {"computed": done, "from_cache": skipped, "checks": checks, "hp": hp, "k": k,
           "seconds_total": time.time() - t0, "quick": CM.QUICK}
    CM.write_json("T2/T2_cells_svdnb.json", out)
    return out
