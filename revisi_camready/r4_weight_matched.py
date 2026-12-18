"""
R-4  Pencocokan jumlah pseudo-rating antar-encoding (menjawab R1.3)
==================================================================
Recall murni, jalur pengguna lama, k terpilih.

Catatan untuk R1.3: saran reviewer "remove the out-group rating" pada encoding full
menghasilkan persis encoding member5 (kelompok sendiri bernilai 5, tanpa rating 1 untuk
kelompok lain). Faktor yang tersisa antara full dan member5 adalah JUMLAH pseudo-rating
(c x alpha: full c = 14, member-only c = 3). R-4 mencocokkan jumlah itu dari grid alpha yang
sudah ada:
  P1: full alpha = 1 (14 pseudo-rating) vs member5 alpha = 4 (12)
  P2: full alpha = 2 (28)               vs member5 alpha = 8 (24)
Pada kedua pasangan, member5 memakai jumlah pseudo-rating yang SEDIKIT LEBIH KECIL, sehingga
bila A(alpha) full tetap lebih besar, perbedaan tidak dapat dijelaskan oleh jumlah/bobot.

Keluarga R4 (12 uji): 2 pasangan x 2 model x {A(alpha), MAE, gap gender}.
  - A(alpha) tidak tersedia per pengguna: estimasi = rata-rata selisih fold, uji NB, plus
    bootstrap per fold (dilaporkan jumlah fold signifikan, seperti catatan b Tabel II).
  - MAE dan gap gender: gabungan + NB (tingkat bukti A/B).
Deskriptif: membermean pada pasangan yang sama, median w_u, cos(F, M), jumlah pseudo-rating.
Aturan keputusan (PRD 4.1): bila A(alpha) full > member5 tingkat NB-signifikan pada kedua
pasangan untuk kedua model, argumen "bukan efek bobot" di IV.C dipertahankan; bila tidak,
kalimat itu dilemahkan.
"""
from __future__ import annotations

import pandas as pd

from revisi_camready import common as CM

PAIRS = {"P1": (("full", 1), ("member5", 4)), "P2": (("full", 2), ("member5", 8))}
DESC_ENC = ["full", "member5", "membermean"]
DESC_ALPHA = [1, 2, 4, 8]


def run() -> dict:
    CM.log("== R-4 pencocokan jumlah pseudo-rating")
    ks = CM.ksel()
    tests = {}
    for pname, ((ea, aa), (eb, ab)) in PAIRS.items():
        for model in ["SVD", "NMF"]:
            sa = CM.spec("warm", model, ks[model], aa, ea)
            sb = CM.spec("warm", model, ks[model], ab, eb)
            for met in ["amp_gender", "mae", "gap_gender"]:
                t = CM.compare(sa, sb, met, fold_boot=(met == "amp_gender"))
                if met == "amp_gender":
                    pf = t["per_fold"].values()
                    t["n_folds_boot_p_lt_05_positive"] = sum(
                        1 for r in pf if r.get("p") is not None and r["p"] < .05 and r["diff"] > 0)
                tests[f"{pname}|{model}|{met}"] = t
    fam = CM.finalize(tests, "R4")
    verdict = {}
    for model in ["SVD", "NMF"]:
        ok = all(fam["tests"][f"{p}|{model}|amp_gender"]["grade"] == "NB-saja signifikan"
                 and fam["tests"][f"{p}|{model}|amp_gender"]["nb"]["mean"] > 0 for p in PAIRS)
        verdict[model] = ok
    rule = ("dipertahankan: A(alpha) full > member5 pada jumlah pseudo-rating yang dicocokkan"
            if all(verdict.values()) else
            "dilemahkan: perbedaan A(alpha) tidak signifikan pada setidaknya satu pasangan")
    desc = []
    for model in ["SVD", "NMF"]:
        for enc in DESC_ENC:
            for a in DESC_ALPHA:
                fu = CM.folds_of(CM.spec("warm", model, ks[model], a, enc))
                if not fu:
                    continue
                pt = [u["point"] for u in fu.values()]
                c = pt[0].get("w_c")
                desc.append({"model": model, "encoding": enc, "alpha": a, "n_folds": len(fu),
                             "c": c, "pseudo_per_user": (c * a) if c is not None else None,
                             "median_w_u": CM._mean([p.get("w_median_w") for p in pt]),
                             "A_alpha": CM._mean([p.get("amp_gender") for p in pt]),
                             "mae": CM._mean([p.get("mae") for p in pt]),
                             "gap_gender": CM._mean([p.get("gap_gender") for p in pt]),
                             "cos_F_M_SVD": CM._mean([p.get("cos_F_M") for p in pt])
                             if model == "SVD" else None})
    res = {"pairs": {k: {"a": f"{v[0][0]} alpha={v[0][1]}", "b": f"{v[1][0]} alpha={v[1][1]}"}
                     for k, v in PAIRS.items()},
           "family": fam, "verdict_per_model": verdict, "decision_rule": rule,
           "descriptive": desc,
           "note_R1_3": "Menghapus rating out-group pada encoding full = encoding member5."}
    CM.write_json("R4/R4_weight_matched.json", res)
    CM.write_csv("R4/R4_tests.csv", pd.DataFrame([CM.table_row(t) for t in fam["tests"].values()]))
    CM.write_csv("R4/R4_descriptive.csv", pd.DataFrame(desc))
    CM.log(f"  R-4 keputusan IV.C: {rule}")
    return res
