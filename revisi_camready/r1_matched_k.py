"""
R-1  SVD vs NMF pada kapasitas yang sama (menjawab R1.1: capacity tidak terkontrol)
==================================================================================
Recall murni. alpha = 0, encoding full, kedua jalur.

Keluarga uji (ditetapkan sebelum melihat hasil):
  R1-anchor    : SVD k terpilih vs NMF k terpilih (= uji paper). Harus mereproduksi angka
                 IV.A paper; dipakai sebagai pemeriksaan kewarasan, bukan klaim baru.
  R1-k-warm    : k = 20 dan k = 200 (kapasitas terpilih masing-masing model) x
                 {MAE, gap gender, gap usia, gap pekerjaan} = 8 uji.
  R1-k-cold    : k = 20 dan k = 200 x {MAE, gap gender}, profil Default = 4 uji.
  R1-k-nbonly  : k = 20 dan k = 200 x {RMSE, P@10} jalur warm, NB saja = 4 uji.
  R1-k-all     : deskriptif, semua k di grid (10, 20, 50, 100, 200) x 4 metrik warm
                 = 20 uji (Holm atas 20), tidak dipakai untuk klaim utama.
Aturan keputusan (PRD 4.1): bila ada uji tingkat A pada R1-k-warm atau R1-k-cold untuk
metrik gap, klaim "gaps do not differ" di abstract, IV.A, dan V wajib diberi syarat.
"""
from __future__ import annotations

import pandas as pd

from revisi_camready import common as CM

PAPER_ANCHOR = {   # IV.A paper (SVD - NMF, existing users, Nadeau-Bengio 95% CI)
    "mae": (-0.0006, -0.0015, 0.0003),
    "gap_gender": (-0.0002, -0.0024, 0.0019),
    "gap_age_ref": (-0.0048, -0.0112, 0.0016),
    "gap_occ": (-0.0009, -0.0050, 0.0033),
}


def _pair(path, k_svd, k_nmf, metric):
    sa = CM.spec(path, "SVD", k_svd, 0)
    sb = CM.spec(path, "NMF", k_nmf, 0)
    t = CM.compare(sa, sb, metric)
    if metric in CM.PER_USER_METRICS:
        t["equivalence"] = CM.equivalence(t, CM.gap_delta(sa, sb, metric))
    return t


def run() -> dict:
    CM.log("== R-1 SVD vs NMF pada k yang sama")
    ks = CM.ksel()
    fam = {}
    anchor = {f"warm|{m}": _pair("warm", ks["SVD"], ks["NMF"], m) for m in CM.PER_USER_METRICS}
    anchor.update({f"cold|{m}": _pair("cold", ks["SVD"], ks["NMF"], m) for m in ["mae", "gap_gender"]})
    anchor.update({f"warm|{m}": _pair("warm", ks["SVD"], ks["NMF"], m) for m in ["rmse", "p10"]})
    fam["R1-anchor"] = CM.finalize(anchor, "R1-anchor")
    check = {}
    for m, (e, lo, hi) in PAPER_ANCHOR.items():
        nb = anchor[f"warm|{m}"]["nb"] or {}
        got = (nb.get("mean"), *(nb.get("ci95") or [None, None]))
        ok = all(g is not None and round(g, 4) == x for g, x in zip(got, (e, lo, hi)))
        check[m] = {"paper": [e, lo, hi], "recall": got, "cocok_4_desimal": ok}
        if not ok:
            CM.issue("R-1", f"anchor {m} tidak mereproduksi paper: {got} vs {(e, lo, hi)}")
    fam["R1-anchor"]["check_vs_paper"] = check

    matched = sorted(set(ks.values()))      # [20, 200]
    fam["R1-k-warm"] = CM.finalize({f"k{k}|{m}": _pair("warm", k, k, m)
                                    for k in matched for m in CM.PER_USER_METRICS}, "R1-k-warm")
    fam["R1-k-cold"] = CM.finalize({f"k{k}|{m}": _pair("cold", k, k, m)
                                    for k in matched for m in ["mae", "gap_gender"]}, "R1-k-cold")
    fam["R1-k-nbonly"] = CM.finalize({f"k{k}|{m}": _pair("warm", k, k, m)
                                      for k in matched for m in ["rmse", "p10"]}, "R1-k-nbonly")
    fam["R1-k-all"] = CM.finalize({f"k{k}|{m}": _pair("warm", k, k, m)
                                   for k in CM.C.KS for m in CM.PER_USER_METRICS}, "R1-k-all")

    # nilai titik gabungan per model per k (untuk baris tambahan Tabel I)
    points = []
    for path in ["warm", "cold"]:
        for model in ["SVD", "NMF"]:
            for k in CM.C.KS:
                sp = CM.spec(path, model, k, 0)
                pr = CM.pool().pooled(sp)
                fu = CM.folds_of(sp)
                row = {"path": path, "model": model, "k": k, "selected": k == ks[model]}
                if pr:
                    row.update({m: pr[0][m] for m in CM.PER_USER_METRICS})
                row["rmse_fold_mean"] = CM._mean([u["point"].get("rmse") for u in fu.values()])
                row["p10_fold_mean"] = CM._mean([u["point"].get("p10") for u in fu.values()])
                points.append(row)
    rule = []
    for fname in ["R1-k-warm", "R1-k-cold"]:
        for name, t in fam[fname]["tests"].items():
            if t["metric"] in CM.GAPS and t["grade"] == "A":
                rule.append(f"{fname}:{name}")
    decision = {"gap_grade_A_on_matched_k": rule,
                "consequence": ("klaim RQ1 'gaps do not differ' WAJIB diberi syarat" if rule else
                                "kesimpulan RQ1 tidak bergantung pada perbedaan k (tidak ada gap "
                                "tingkat A pada k yang sama)")}
    res = {"families": fam, "pooled_points": points, "decision_rule": decision}
    CM.write_json("R1/R1_matched_k.json", res)
    rows = [CM.table_row(t) for f in fam.values() for t in f["tests"].values()]
    CM.write_csv("R1/R1_tests.csv", pd.DataFrame(rows))
    CM.write_csv("R1/R1_pooled_points.csv", pd.DataFrame(points))
    CM.log(f"  R-1 anchor cocok paper: {all(v['cocok_4_desimal'] for v in check.values())}")
    CM.log(f"  R-1 keputusan: {decision['consequence']}")
    return res
