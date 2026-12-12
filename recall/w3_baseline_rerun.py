"""
w3_baseline_rerun.py
====================
W3: satu-satunya pelatihan dalam recall. BaselineOnly (mu + b_u + b_i) dilatih ulang per fold
dengan logika src.evaluation.baseline_cell apa adanya, lalu DITAMBAH:
  warm : DP (dp_block) dan P@10 (Top-10 dari skor mu + b_u + b_i, film yang sudah ditonton
         dikecualikan seperti warm_cell; ambang popularitas eligible_items) dan P@10 tanpa ambang.
  cold : DP dan P@10. Skor mu + b_i sama untuk semua pengguna baru sehingga hanya ada satu
         daftar Top-10 (eligible_items(ts2, warm_r)).
Hasil disimpan hanya ke outputs/bab4_recall/03_baseline_rerun/ (TIDAK ke cache_v3.3), lalu
dibandingkan dengan cache_v3.3/baseline__s{f}.pkl (toleransi 1e-6). Bila ada yang gagal,
DP dan P@10 rerun tidak dipakai oleh W4.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from recall import io_utils as IO
from src import config as C
from src import data as D
from src import evaluation as EV
from src import features as F
from src import models as MD

CHECK_TOL = 1e-6
SUMMARY_METRICS = ["mae", "rmse", "gap_gender", "gap_age_ref", "gap_occ", "dp_g", "dp_u", "dp_o",
                   "p10", "p10_nothr"]


def baseline_cell_full(ctx: EV.SeedContext) -> dict:
    """Salinan evaluation.baseline_cell + DP + P@10 (kedua jalur)."""
    from surprise import BaselineOnly
    tr, te = ctx.split.train_df, ctx.split.test_df
    out = {"key": {"path": "baseline", "seed": ctx.seed}}
    ts = F.build_trainset(tr, ctx.users, [], 0)
    algo = BaselineOnly(verbose=False)
    algo.fit(ts)
    ru, ri = ts._raw2inner_id_users, ts._raw2inner_id_items
    bu, bi, mu = np.asarray(algo.bu), np.asarray(algo.bi), ts.global_mean
    u = np.array([ru.get(x, -1) for x in te.userId]); i = np.array([ri.get(x, -1) for x in te.movieId])
    est = np.full(len(te), mu)
    est[u >= 0] += bu[u[u >= 0]]; est[i >= 0] += bi[i[i >= 0]]
    est = np.clip(est, *C.RATING_SCALE)
    ae, se, n = EV._per_user(te, est, ctx.warm_units)
    pw, rw = EV.accuracy_block(ae, se, n, ctx.wlab, ctx.W_warm, ctx.seed, "warm")
    ae_s, se_s, n_s = EV._per_user(te, est, ctx.cold_units)
    ps, rs = EV.accuracy_block(ae_s, se_s, n_s, ctx.clab, ctx.W_cold, ctx.seed, "cold")
    pw.update({f"sub_{k_}": v for k_, v in ps.items() if not isinstance(v, dict) and k_ != "worst_age"})
    # ---- tambahan W3 (warm): DP dan P@10
    pw.update(EV.dp_block(est, te, ctx.users))
    rows = np.array([ru[x] for x in ctx.warm_units])
    S = mu + bu[rows][:, None] + bi[None, :]          # skor mu + b_u + b_i, seluruh item film
    all_seen = MD.seen_lists(ts)
    seen = [all_seen[r] for r in rows]
    raw_items = np.array([ts.to_raw_iid(j) if not F.is_pseudo(ts.to_raw_iid(j)) else -1
                          for j in range(ts.n_items)], dtype=object)
    top10 = MD.topn_from_scores(S, MD.eligible_items(ts, tr), C.TOP_N_SMALL, seen)
    top10_nt = MD.topn_from_scores(S, MD.movie_items(ts), C.TOP_N_SMALL, seen)
    del S
    pw.update(EV.precision_block(raw_items[top10], ctx.warm_units, ctx.rel_warm, ctx.wlab))
    pw.update(EV.precision_block(raw_items[top10_nt], ctx.warm_units, ctx.rel_warm, ctx.wlab,
                                 "p10_nothr"))
    out["warm"] = {"point": pw}
    # ---- cold: mu + b_i dari data pengguna lama (logika baseline_cell)
    wr, cr = ctx.split.warm_r, ctx.split.cold_r
    ts2 = F.build_trainset(wr, ctx.users, [], 0)
    algo2 = BaselineOnly(verbose=False)
    algo2.fit(ts2)
    ri2 = ts2._raw2inner_id_items
    i2 = np.array([ri2.get(x, -1) for x in cr.movieId])
    bi2 = np.asarray(algo2.bi)
    est2 = np.full(len(cr), ts2.global_mean)
    est2[i2 >= 0] += bi2[i2[i2 >= 0]]
    est2 = np.clip(est2, *C.RATING_SCALE)
    ae2, se2, n2 = EV._per_user(cr, est2, ctx.cold_units)
    pc, rc = EV.accuracy_block(ae2, se2, n2, ctx.clab, ctx.W_cold, ctx.seed, "cold")
    # ---- tambahan W3 (cold): DP dan P@10 (satu daftar Top-10 untuk semua pengguna baru)
    pc.update(EV.dp_block(est2, cr, ctx.users))
    S2 = (ts2.global_mean + bi2)[None, :]
    raw2 = np.array([ts2.to_raw_iid(j) if not F.is_pseudo(ts2.to_raw_iid(j)) else -1
                     for j in range(ts2.n_items)], dtype=object)
    U = len(ctx.cold_units)
    t10 = np.repeat(MD.topn_from_scores(S2, MD.eligible_items(ts2, wr), C.TOP_N_SMALL), U, axis=0)
    t10_nt = np.repeat(MD.topn_from_scores(S2, MD.movie_items(ts2), C.TOP_N_SMALL), U, axis=0)
    pc.update(EV.precision_block(raw2[t10], ctx.cold_units, ctx.rel_cold, ctx.clab))
    pc.update(EV.precision_block(raw2[t10_nt], ctx.cold_units, ctx.rel_cold, ctx.clab, "p10_nothr"))
    pc["top10_movieIds"] = [int(x) for x in raw2[t10[0]]]
    out["cold"] = {"point": pc}
    return out


def _scalars(point: dict) -> dict:
    return {k: v for k, v in point.items() if not isinstance(v, (dict, list, np.ndarray))
            or k == "top10_movieIds"}


def check_metrics(point: dict) -> list:
    keys = ["mae", "rmse", "gap_gender", "gap_age_ref", "gap_occ"]
    keys += [k for k in point if k.startswith(("mae_g_", "mae_u_", "mae_o_"))]
    return keys


def run(folds=None, data=None) -> dict:
    IO.log("== W3 rerun BaselineOnly (satu-satunya pelatihan)")
    if C.QUICK_MODE:
        raise RuntimeError("QUICK_MODE harus False (PRD batasan 4)")
    folds = list(C.SEEDS) if folds is None else [int(f) for f in folds]
    ratings, users, movies = data if data is not None else D.load_movielens()
    check_rows = []
    chk_file = IO.DIRS["W3"] / "baseline_rerun_check.csv"
    if chk_file.exists():   # pertahankan hasil fold lain bila hanya sebagian fold dijalankan
        old = pd.read_csv(chk_file)
        check_rows = old[~old.fold.isin(folds)].to_dict(orient="records")
    for f in folds:
        t0 = time.perf_counter()
        ctx = EV.SeedContext(ratings, users, movies, f)
        res = baseline_cell_full(ctx)
        sec = time.perf_counter() - t0
        out = {"fold": f, "model": "BaselineOnly (Surprise, ALS bawaan)",
               "logic": "src.evaluation.baseline_cell + dp_block + P@10 (recall/w3_baseline_rerun.py)",
               "warm": _scalars(res["warm"]["point"]), "cold": _scalars(res["cold"]["point"])}
        IO.write_json(IO.w3_fold_file(f), out)
        cache = IO.cache_baseline(f)
        for path in ["warm", "cold"]:
            cp, rp = cache[path]["point"], out[path]
            for met in check_metrics(cp):
                a, b = cp.get(met), rp.get(met)
                diff = abs(float(a) - float(b)) if a is not None and b is not None else np.nan
                check_rows.append({"fold": f, "path": path, "metric": met, "cache": a, "rerun": b,
                                   "abs_diff": diff, "pass": bool(np.isfinite(diff) and diff <= CHECK_TOL)})
        IO.log(f"  fold {f}: warm MAE {out['warm']['mae']:.4f} DPg {out['warm']['dp_g']:.4f} "
               f"P@10 {out['warm']['p10']:.4f} | cold MAE {out['cold']['mae']:.4f} "
               f"DPg {out['cold']['dp_g']:.4f} P@10 {out['cold']['p10']:.4f}")
    chk = pd.DataFrame(check_rows).sort_values(["fold", "path", "metric"]).reset_index(drop=True)
    IO.write_csv(chk, chk_file)
    all_pass = bool(len(chk) and chk["pass"].all())
    have_all = all(IO.w3_fold_file(f).exists() for f in C.SEEDS)
    status = "LULUS" if all_pass and set(chk.fold) == set(C.SEEDS) else \
        ("LULUS SEBAGIAN (belum semua fold)" if all_pass else "W3 GAGAL REPRODUKSI")
    if not all_pass:
        bad = chk[~chk["pass"]]
        IO.issue("W3", f"W3 GAGAL REPRODUKSI: {len(bad)} metrik melebihi toleransi {CHECK_TOL}; "
                       f"contoh {bad.head(5).to_dict(orient='records')}. DP dan P@10 rerun tidak dipakai.")
    IO.log(f"  W3 pemeriksaan kewarasan: {status} ({int(chk['pass'].sum())}/{len(chk)} lulus, "
           f"maks |selisih| {chk.abs_diff.max():.2e})")
    if have_all:
        write_summary()
    return {"status": status, "n_checks": int(len(chk)), "n_pass": int(chk["pass"].sum()),
            "max_abs_diff": float(chk.abs_diff.max())}


def write_summary() -> pd.DataFrame:
    res = {f: IO.read_json(IO.w3_fold_file(f)) for f in C.SEEDS}
    rows = []
    for path in ["warm", "cold"]:
        for met in SUMMARY_METRICS:
            v = [res[f][path].get(met) for f in C.SEEDS]
            v = np.asarray([x for x in v if x is not None], float)
            rows.append({"path": path, "metric": met, "mean": float(v.mean()) if v.size else None,
                         "sd": float(v.std(ddof=1)) if v.size > 1 else None, "n_folds": int(v.size),
                         **{f"fold{f}": res[f][path].get(met) for f in C.SEEDS}})
    df = pd.DataFrame(rows)
    IO.write_csv(df, IO.DIRS["W3"] / "baseline_full_summary.csv")
    return df


def status_from_disk() -> dict:
    """Status W3 tanpa melatih (dipakai --skip-rerun)."""
    chk_file = IO.DIRS["W3"] / "baseline_rerun_check.csv"
    if not chk_file.exists() or not all(IO.w3_fold_file(f).exists() for f in C.SEEDS):
        IO.issue("W3", "hasil W3 belum ada di folder keluaran (--skip-rerun); W4 memakai MAE baseline "
                       "dari cache saja, DP dan P@10 baseline tidak tersedia")
        return {"status": "TIDAK TERSEDIA"}
    chk = pd.read_csv(chk_file)
    ok = bool(chk["pass"].all()) and set(chk.fold) == set(C.SEEDS)
    if not ok:
        IO.issue("W3", "W3 GAGAL REPRODUKSI (dari baseline_rerun_check.csv); DP dan P@10 rerun tidak dipakai")
    write_summary()
    IO.log(f"  W3 (dari disk): {'LULUS' if ok else 'W3 GAGAL REPRODUKSI'}")
    return {"status": "LULUS" if ok else "W3 GAGAL REPRODUKSI", "n_checks": int(len(chk)),
            "n_pass": int(chk["pass"].sum()), "max_abs_diff": float(chk.abs_diff.max())}
