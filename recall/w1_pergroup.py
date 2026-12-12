"""
w1_pergroup.py
==============
W1: MAE per kelompok demografis untuk kedua jalur, k terpilih, encoding full, semua alpha
(dan semua kategori input jalur cold), ditambah BaselineOnly dari cache_v3.3.

Setiap kesenjangan dihitung dua cara:
  (a) mean_of_fold_gaps : kesenjangan per fold lalu dirata-rata (definisi analysis.aggregate)
  (b) gap_of_mean_groups: MAE kelompok dirata-rata antar fold lalu dihitung kesenjangannya
Rumus kesenjangan memakai ulang src.evaluation._gaps.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from recall import io_utils as IO
from src import config as C
from src import evaluation as EV

GAPS = ["gap_gender", "gap_age_ref", "gap_occ"]
ATTR_COLS = {
    "gender": [(g, f"mae_g_{g}") for g in C.GENDER_ORDER],
    "age_group": [(a, f"mae_u_{a}") for a in C.AGE_ORDER],
    "occ_group": [(o, f"mae_o_{o}") for o in C.OCC_GROUP_ORDER],
}
DEFINITIONS = {k: C.DISPARITY_LABELS[k] for k in GAPS}
DEFINITIONS["mean_of_fold_gaps"] = ("kesenjangan dihitung per fold dari MAE kelompok fold itu, lalu "
                                    "dirata-rata antar fold (= analysis.aggregate)")
DEFINITIONS["gap_of_mean_groups"] = ("MAE setiap kelompok dirata-rata antar fold, lalu kesenjangan "
                                     "dihitung dari rata-rata itu (= membaca dari Tabel 4.3)")


def _gaps_of(gm: dict) -> dict:
    g, a, o = EV._gaps(gm)
    return {"gap_gender": float(np.ravel(g)[0]), "gap_age_ref": float(np.ravel(a)[0]),
            "gap_occ": float(np.ravel(o)[0])}


def _sd(v):
    v = np.asarray(v, float)
    return float(v.std(ddof=1)) if v.size > 1 else None


def build_record(meta: dict, points: dict, check_gap_cols: bool = True) -> tuple:
    """points: {fold: dict titik metrik}. Kembali (record, baris CSV panjang, pemeriksaan)."""
    points = {f: {k: (None if isinstance(v, float) and not np.isfinite(v) else v)
                  for k, v in p.items()} for f, p in points.items()}
    folds = sorted(points)
    rec = dict(meta)
    rec["folds"] = folds
    groups, long_rows = {}, []
    for attr, cols in ATTR_COLS.items():
        groups[attr] = {}
        for gname, col in cols:
            vals = [points[f].get(col) for f in folds]
            if any(v is None for v in vals):
                continue
            groups[attr][gname] = {"per_fold": [float(v) for v in vals],
                                   "mean": float(np.mean(vals)), "sd": _sd(vals)}
            for f, v in zip(folds, vals):
                long_rows.append({**{k: meta[k] for k in ("path", "scenario", "model", "k", "alpha")},
                                  "fold": f, "attribute": attr, "group": gname, "mae": float(v)})
    rec["groups"] = groups
    per_fold_gaps = {}
    checks = []
    for f in folds:
        gm = {attr: {g: points[f][col] for g, col in cols if points[f].get(col) is not None}
              for attr, cols in ATTR_COLS.items()}
        per_fold_gaps[f] = _gaps_of(gm)
        if check_gap_cols:
            for met in GAPS:
                stored = points[f].get(met)
                if stored is not None:
                    checks.append(abs(per_fold_gaps[f][met] - float(stored)))
    mean_groups = {attr: {g: v["mean"] for g, v in d.items()} for attr, d in groups.items()}
    gom = _gaps_of(mean_groups)
    rec["gaps"] = {}
    for met in GAPS:
        stored = [points[f].get(met) for f in folds]
        pf = [float(s) if s is not None else per_fold_gaps[f][met] for f, s in zip(folds, stored)]
        rec["gaps"][met] = {"per_fold": pf, "mean_of_fold_gaps": float(np.mean(pf)),
                            "sd_of_fold_gaps": _sd(pf), "gap_of_mean_groups": gom[met],
                            "a_minus_b": float(np.mean(pf) - gom[met])}
    rec["max_abs_diff_recomputed_vs_stored_gap"] = float(max(checks)) if checks else None
    return rec, long_rows


def run() -> dict:
    IO.log("== W1 pergroup")
    d = IO.table()
    ksel = IO.k_selected()
    agg = IO.aggregate()
    sub = d[(d.encoding == "full") & (d.variant == "-") &
            (d.k == d.model.map(ksel))]
    records, long_rows, agg_checks = [], [], []
    for (path, sc, m, a), grp in sub.groupby(["path", "scenario", "model", "alpha"], sort=True):
        points = {int(r["seed"]): r for r in grp.to_dict(orient="records")}
        meta = {"path": path, "scenario": sc, "model": m, "k": ksel[m], "alpha": int(a),
                "encoding": "full"}
        rec, rows = build_record(meta, points)
        # kriteria lulus: (a) = analysis.aggregate hingga 1e-9
        ar = agg[(agg.path == path) & (agg.scenario == sc) & (agg.model == m) &
                 (agg.k == ksel[m]) & (agg.alpha == a) & (agg.encoding == "full") &
                 (agg.variant == "-")]
        rec["check_vs_aggregate"] = {}
        for met in GAPS:
            if len(ar) != 1:
                rec["check_vs_aggregate"][met] = None
                continue
            diff = abs(rec["gaps"][met]["mean_of_fold_gaps"] - float(ar[met].iloc[0]))
            rec["check_vs_aggregate"][met] = {"aggregate": float(ar[met].iloc[0]),
                                              "abs_diff": diff, "pass": diff <= 1e-9}
            agg_checks.append({"path": path, "scenario": sc, "model": m, "alpha": int(a),
                               "metric": met, "mean_of_fold_gaps": rec["gaps"][met]["mean_of_fold_gaps"],
                               "aggregate": float(ar[met].iloc[0]), "abs_diff": diff,
                               "pass": diff <= 1e-9})
        records.append(rec)
        long_rows += rows

    # BaselineOnly dari cache, dibandingkan dengan W3 bila tersedia
    w3 = IO.w3_results(require_pass=False)
    baseline = []
    for path in ["warm", "cold"]:
        points = {f: IO.cache_baseline(f)[path]["point"] for f in C.SEEDS}
        meta = {"path": path, "scenario": "-", "model": "BaselineOnly", "k": None, "alpha": None,
                "encoding": "-", "source": "outputs/cache_v3.3/baseline__s{f}.pkl [path]['point']"}
        rec, rows = build_record(meta, points)
        if w3:
            diffs = []
            for f in C.SEEDS:
                for attr, cols in ATTR_COLS.items():
                    for _, col in cols:
                        a_, b_ = points[f].get(col), w3[f][path].get(col)
                        if a_ is not None and b_ is not None:
                            diffs.append(abs(a_ - b_))
            rec["check_vs_w3"] = {"max_abs_diff": float(max(diffs)), "pass": max(diffs) <= 1e-6}
        else:
            rec["check_vs_w3"] = None
        baseline.append(rec)
        long_rows += rows

    chk = pd.DataFrame(agg_checks)
    n_fail = int((~chk["pass"]).sum()) if len(chk) else -1
    if n_fail:
        IO.issue("W1", f"{n_fail} kesenjangan (a) tidak sama dengan analysis.aggregate (> 1e-9)")
    max_rc = max((r["max_abs_diff_recomputed_vs_stored_gap"] or 0) for r in records + baseline)
    IO.log(f"  W1: {len(records)} record model, {len(baseline)} record baseline; "
           f"cek (a) vs aggregate: {len(chk) - max(n_fail, 0)}/{len(chk)} lulus (maks selisih "
           f"{chk.abs_diff.max():.2e}); maks selisih gap hitung ulang vs tersimpan {max_rc:.2e}")
    out = {"source": {"json": "outputs/hasil_running_opsiC_v3.json", "json_sha256": IO.main_json_sha(),
                      "k_selected": ksel, "filter": "encoding = full, variant = -, k = k_selected"},
           "definitions": DEFINITIONS,
           "check_summary": {"n_checks": int(len(chk)), "n_fail": n_fail,
                             "max_abs_diff": float(chk.abs_diff.max()) if len(chk) else None,
                             "criterion": "|mean_of_fold_gaps - aggregate| <= 1e-9"},
           "records": records, "baseline": baseline}
    IO.write_json(IO.DIRS["W1"] / "pergroup.json", out)
    ldf = pd.DataFrame(long_rows)
    for path in ["warm", "cold"]:
        IO.write_csv(ldf[ldf.path == path].reset_index(drop=True),
                     IO.DIRS["W1"] / f"pergroup_{path}.csv")
    return out
