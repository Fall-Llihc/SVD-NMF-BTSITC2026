"""
w5_verifikasi.py
================
W5: verifikasi angka Bab 4 (butir CEK) terhadap JSON utama, hasil W1 sampai W3.
Untuk setiap butir: nilai dari JSON (atau dihitung dari JSON), kunci JSON, nilai draft
(Lampiran A PRD), status cocok/tidak cocok/tidak ditemukan, dan penjelasan bila tidak cocok.
Tingkat bukti dan status klaim dibaca apa adanya dari JSON (tidak diturunkan ulang).

Aturan cocok: |nilai JSON - nilai draft| <= setengah satuan digit terakhir draft (pembulatan).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from recall import io_utils as IO
from src import config as C

F = IO.fnum
GAPS = ["gap_gender", "gap_age_ref", "gap_occ"]
GAP_SYM = {"gap_gender": "ΔG", "gap_age_ref": "ΔA", "gap_occ": "ΔO",
           "rgap_gender": "ΔG relatif", "rgap_age_ref": "ΔA relatif",
           "rgap_occ": "ΔO relatif"}
PATH_ID = {"warm": "Lama", "cold": "Baru"}


# ==========================================================================
# Bantu
# ==========================================================================
def _match(val, draft, nd):
    if val is None or draft is None or (isinstance(val, float) and not np.isfinite(val)):
        return None
    return abs(float(val) - float(draft)) <= 0.5 * 10 ** (-nd) + 1e-12


class Item:
    def __init__(self, id_, title, keys):
        self.d = {"id": id_, "title": title, "json_keys": keys, "checks": [], "notes": [],
                  "tables": {}, "status": None}

    def chk(self, label, val, key, draft=None, nd=4, kind="num"):
        if kind == "num":
            ok = _match(val, draft, nd) if draft is not None else None
            st = ("tidak ditemukan" if val is None else
                  "cocok" if ok else "tidak cocok" if ok is False else "dilaporkan")
            if ok is False and abs(float(val) - float(draft)) <= 10 ** (-nd) + 1e-12:
                st = (f"tidak cocok (digit terakhir; nilai benar {F(float(val), nd)})")
        else:   # teks/kategori
            ok = None if draft is None else (str(val) == str(draft))
            st = ("tidak ditemukan" if val is None else
                  "cocok" if ok else "tidak cocok" if ok is False else "dilaporkan")
        self.d["checks"].append({"label": label, "json_value": val, "json_key": key,
                                 "draft_value": draft, "nd": nd, "status": st})
        return st

    def note(self, s):
        self.d["notes"].append(s)

    def table(self, name, rows):
        self.d["tables"][name] = rows

    def finish(self, status=None):
        sts = [c["status"] for c in self.d["checks"]]
        if status:
            self.d["status"] = status
        elif any(s.startswith("tidak cocok") for s in sts):
            only_digit = all("digit terakhir" in s for s in sts if s.startswith("tidak cocok"))
            self.d["status"] = "tidak cocok" + (" (hanya digit terakhir)" if only_digit else "")
        elif "tidak ditemukan" in sts and "cocok" not in sts:
            self.d["status"] = "tidak ditemukan"
        elif "cocok" in sts:
            self.d["status"] = "cocok" if "tidak ditemukan" not in sts else "cocok (sebagian kunci tidak ditemukan)"
        else:
            self.d["status"] = "dilaporkan"
        return self.d


def _agg(path, m, met, a=0, enc="full", sc=None):
    ag = IO.aggregate()
    ks = IO.k_selected()
    sc = sc or ("-" if path == "warm" else "default")
    r = ag[(ag.path == path) & (ag.scenario == sc) & (ag.model == m) & (ag.k == ks[m]) &
           (ag.alpha == a) & (ag.encoding == enc) & (ag.variant == "-")]
    return float(r[met].iloc[0]) if len(r) and pd.notna(r[met].iloc[0]) else None


def _pts(path, m, met, a=0, enc="full", sc=None):
    d = IO.table()
    ks = IO.k_selected()
    sc = sc or ("-" if path == "warm" else "default")
    s = d[(d.path == path) & (d.scenario == sc) & (d.model == m) & (d.k == ks[m]) &
          (d.alpha == a) & (d.encoding == enc) & (d.variant == "-")].set_index("seed")[met]
    return {int(f): float(v) for f, v in s.items()}


def _per_seed_means(per_seed, name):
    return [per_seed[s][name]["mean"] for s in sorted(per_seed, key=int)
            if per_seed[s].get(name) and per_seed[s][name].get("mean") is not None]


def _tier_letter(t):
    return None if t is None else ("-" if t == "-" else t.split(" ")[0])


def _bl_points(path):
    return {f: IO.cache_baseline(f)[path]["point"] for f in C.SEEDS}


# ==========================================================================
# Butir
# ==========================================================================
DRAFT_46 = {  # (path, met): (baseline, svd, nmf, (svd_diff, lo, hi, tier), (nmf_diff, lo, hi, tier))
    ("warm", "gap_gender"): (0.0283, 0.0349, 0.0352, (0.0066, 0.0033, 0.0099, "A"), (0.0068, 0.0041, 0.0096, "A")),
    ("warm", "gap_age_ref"): (0.0954, 0.0650, 0.0698, (-0.0304, -0.0343, -0.0266, "A"), (-0.0257, -0.0320, -0.0194, "A")),
    ("warm", "gap_occ"): (0.0487, 0.0334, 0.0343, (-0.0147, -0.0207, -0.0086, "A"), (-0.0138, -0.0171, -0.0105, "C")),
    ("cold", "gap_gender"): (0.0197, 0.0210, 0.0262, (0.0011, -0.0068, 0.0089, "-"), (0.0055, -0.0130, 0.0241, "-")),
    ("cold", "gap_age_ref"): (0.1057, 0.1119, 0.1222, (0.0055, -0.0093, 0.0203, "-"), (0.0156, -0.0117, 0.0428, "-")),
    ("cold", "gap_occ"): (0.0709, 0.0763, 0.0784, (0.0017, -0.0141, 0.0175, "-"), (0.0020, -0.0273, 0.0312, "-")),
}


def t01():
    A = IO.analysis()
    cf, IS = A["confound"], A["inference_summary"]["tests"]["F8"]
    it = Item("T-01", "Tabel 4.6: Baseline, SVD, NMF, selisih, IK, tingkat; asal kolom selisih",
              ["analysis.confound.baseline_points", "analysis.aggregate", "analysis.confound.decisions",
               "analysis.confound.per_seed", "analysis.pooled.confound.decisions",
               "analysis.inference_summary.tests.F8"])
    rec_rows = []
    for (path, met), (db, ds, dn, dsv, dnm) in DRAFT_46.items():
        lab = f"{PATH_ID[path]} {GAP_SYM[met]}"
        bp = cf["baseline_points"].get(f"baseline|{path}|{met}", {}).get("mean")
        it.chk(f"{lab} Baseline", bp, f"confound.baseline_points['baseline|{path}|{met}'].mean", db)
        blp = {f: _bl_points(path)[f][met] for f in C.SEEDS}
        for m, dv, (dd, dlo, dhi, dt) in [("SVD", ds, dsv), ("NMF", dn, dnm)]:
            name = f"{m}|{path}|{met}"
            col = _agg(path, m, met)
            it.chk(f"{lab} kolom {m}", col, f"aggregate[{path},{m},a0].{met}", dv)
            dec = cf["decisions"].get(name, {})
            boot = (dec.get("mean_diff") or {}).get("mean")
            it.chk(f"{lab} selisih {m} - baseline", boot, f"confound.decisions['{name}'].mean_diff.mean", dd)
            ci_boot = IO.nb_ci(_per_seed_means(cf["per_seed"], name))["ci95_nb"]
            it.chk(f"{lab} IK bawah {m}", ci_boot[0], f"NB atas confound.per_seed[*]['{name}'].mean", dlo)
            it.chk(f"{lab} IK atas {m}", ci_boot[1], f"NB atas confound.per_seed[*]['{name}'].mean", dhi)
            tier = IS.get(name, {}).get("tingkat_bukti")
            it.chk(f"{lab} tingkat {m}", _tier_letter(tier), f"inference_summary.tests.F8['{name}'].tingkat_bukti",
                   dt, kind="text")
            mp = _pts(path, m, met)
            pd_ = [mp[f] - blp[f] for f in C.SEEDS]
            ci_pt = IO.nb_ci(pd_)
            pooled = ((A["pooled"]["confound"]["decisions"].get(name) or {}).get("mean_diff") or {}).get("mean")
            rec_rows.append({"baris": f"{lab} {m}", "kolom_baseline": bp, "kolom_model": col,
                             "selisih_kolom (model - baseline)": None if col is None or bp is None else col - bp,
                             "selisih_draft (rata-rata bootstrap per fold)": boot,
                             "IK_NB_draft": ci_boot,
                             "selisih_titik_per_fold (disarankan)": ci_pt["mean"],
                             "IK_NB_titik (disarankan)": ci_pt["ci95_nb"],
                             "selisih_gabungan (pooled)": pooled,
                             "tingkat_JSON": tier,
                             "status_klaim_JSON": IS.get(name, {}).get("status")})
    it.table("sumber_kolom_tabel_4_6", rec_rows)
    st = IS.get("SVD|warm|gap_age_ref", {}).get("status")
    it.chk("Lama ΔA SVD berstatus kokoh (robust)", st, "inference_summary.tests.F8['SVD|warm|gap_age_ref'].status",
           "robust", kind="text")
    it.note("Kolom Baseline = confound.baseline_points (rata-rata titik 5 fold); kolom SVD/NMF = "
            "analysis.aggregate (rata-rata titik 5 fold). Kolom selisih dan IK = "
            "confound.decisions[...].mean_diff.mean, yaitu rata-rata antar fold dari RATA-RATA "
            "REPLIKAT BOOTSTRAP selisih gap (src.analysis._diff_test: mean = d.mean() atas 9.999 "
            "replikat), dengan IK Nadeau-Bengio atas 5 nilai per fold itu. Gap adalah fungsi max/abs "
            "dari rata-rata kelompok sehingga rata-rata bootstrap-nya bias ke atas terhadap nilai "
            "titik, dan biasnya berbeda antara model dan baseline. Karena itu selisih di draft tidak "
            "sama dengan kolom model dikurangi kolom baseline (contoh SVD Lama ΔO: kolom "
            "0,0334 − 0,0487 = −0,0153, sedangkan selisih tertulis −0,0147). Sebab (i) "
            "dan (ii) pada Lampiran B tidak berlaku: fold, sel, dan baris sama; nilai bukan dari "
            "pooled.confound (pooled SVD Lama ΔO = −0,0150).")
    it.note("Rekomendasi: pakai satu estimasi untuk nilai dan selisih, yaitu titik per fold. Selisih = "
            "rata-rata selisih titik per fold (sama persis dengan kolom model − kolom baseline) "
            "dengan IK Nadeau-Bengio atas 5 selisih titik per fold. Konvensi ini sama dengan Tabel 4.2 "
            "dan Tabel 4.4 (diverifikasi pada X-4.2 dan X-4.4). Kolom tingkat tetap dari "
            "inference_summary (tidak diturunkan ulang). Nilai pengganti ada di tabel "
            "sumber_kolom_tabel_4_6 (kolom 'disarankan').")
    return it.finish()


def t04():
    A = IO.analysis()
    IS = A["inference_summary"]
    it = Item("T-04", "Uji F2 dan F8-relatif bertingkat A atau C",
              ["analysis.inference_summary.tests.F2", "analysis.inference_summary.tests['F8-relatif']",
               "analysis.inference_summary.evidence_tiers", "analysis.alpha_effect.per_seed",
               "analysis.confound.relative.per_seed"])
    for fam, per_seed, draft in [("F2", A["alpha_effect"]["per_seed"], {"A": 4, "C": 1}),
                                 ("F8-relatif", A["confound"]["relative"]["per_seed"], {"A": 3, "C": 3})]:
        rows = []
        for name, v in IS["tests"][fam].items():
            t = _tier_letter(v["tingkat_bukti"])
            if t not in ("A", "C"):
                continue
            pm = _per_seed_means(per_seed, name)
            ci = IO.nb_ci(pm)
            rows.append({"uji": name, "tingkat": v["tingkat_bukti"], "status": v["status"],
                         "arah_gabungan": v["arah"], "selisih_gabungan": v["selisih_gabungan"],
                         "selisih_per_fold_rata2": ci["mean"], "IK95_NB_per_fold": ci["ci95_nb"],
                         "p_NB": v["p_nadeau_bengio"], "p_NB_holm": v["p_nadeau_bengio_holm"],
                         "putusan_per_fold": v["putusan_per_fold"], "putusan_gabungan": v["putusan_gabungan"]})
        it.table(fam, rows)
        tiers = IS["evidence_tiers"].get(fam, {})
        for L, n in draft.items():
            got = sum(c for k, c in tiers.items() if _tier_letter(k) == L)
            it.chk(f"{fam}: jumlah hasil {L} (Tabel 4.1)", got, f"inference_summary.evidence_tiers['{fam}']",
                   n, nd=0)
    it.note("Arah: +1 = naik (m(α) > m(0) untuk F2; model > baseline untuk F8-relatif), −1 = "
            "turun, 0 = tidak signifikan pada analisis gabungan. Tingkat C berarti tidak signifikan pada "
            "analisis gabungan tetapi signifikan pada uji per fold atau Nadeau-Bengio. IK adalah IK NB "
            "atas rata-rata bootstrap per fold (per_seed[*].mean), sama dengan konvensi kolom selisih "
            "Tabel 4.6.")
    return it.finish()


def t06():
    A = IO.analysis()
    IS = A["inference_summary"]["tests"]["F1"]
    h1 = A["h1"]
    it = Item("T-06", "Enam baris F1: p_holm (gabungan dan NB), arah, jumlah fold signifikan; asal p = 0,14",
              ["analysis.inference_summary.tests.F1", "analysis.h1.decisions", "analysis.h1.per_seed",
               "analysis.pooled.h1.decisions"])
    rows = []
    for name, v in IS.items():
        dec = h1["decisions"].get(name, {})
        pdec = A["pooled"]["h1"]["decisions"].get(name, {})
        rows.append({"uji": name, "p_holm_NB": v["p_nadeau_bengio_holm"], "p_NB": v["p_nadeau_bengio"],
                     "p_holm_gabungan": None,
                     "putusan_gabungan": pdec.get("verdict"), "selisih_gabungan": v["selisih_gabungan"],
                     "arah_gabungan": v["arah"], "tingkat": v["tingkat_bukti"], "status": v["status"],
                     "fold_sig_SVD_lebih_bias": dec.get("n_sig_positive"),
                     "fold_sig_NMF_lebih_bias": dec.get("n_sig_negative"),
                     "putusan_per_fold": dec.get("verdict")})
    it.table("F1", rows)
    it.chk("F1 cold|gap_gender tingkat (Tabel 4.4: B, NMF lebih besar)",
           _tier_letter(IS["cold|gap_gender"]["tingkat_bukti"]), "inference_summary.tests.F1['cold|gap_gender']",
           "B", kind="text")
    it.chk("F1 cold|gap_gender arah (−1 = NMF lebih bias)", IS["cold|gap_gender"]["arah"],
           "inference_summary.tests.F1['cold|gap_gender'].arah", -1, nd=0)
    it.chk("p_holm analisis gabungan F1", None, "analysis.pooled.h1 (per_seed dibuang oleh _strip_missing)")
    a, b = _pts("warm", "SVD", "mae"), _pts("warm", "NMF", "mae")
    r = IO.nb_ci([a[f] - b[f] for f in C.SEEDS])
    it.chk("p = 0,14 untuk selisih MAE pengguna lama SVD − NMF", r["p"],
           "dihitung: uji t Nadeau-Bengio atas 5 selisih MAE titik per fold (analysis.table)", 0.14, nd=2)
    from scipy import stats
    it.note(f"p = 0,14 direproduksi oleh uji t terkoreksi Nadeau-Bengio (faktor 1/5 + 1/4, df = 4) atas "
            f"selisih MAE titik per fold (p = {r['p']:.4f}); bukan uji t berpasangan biasa "
            f"(p = {stats.ttest_rel(list(a.values()), list(b.values())).pvalue:.4f}) dan bukan Wilcoxon. "
            "Uji ini tidak tersimpan di JSON karena MAE bukan metrik keluarga F1; tuliskan sumbernya "
            "di naskah sebagai uji deskriptif.")
    it.note("p_holm analisis gabungan tidak tersimpan: pooled_analysis memanggil _strip_missing yang "
            "membuang per_seed (tempat p dan p_holm). Yang tersedia: putusan gabungan (naik/turun/"
            "tidak berbeda) dan selisih gabungan.")
    return it.finish()


def x42():
    it = Item("X-4.2", "Tabel 4.2 (α = 0): MAE, RMSE, P@10, Baseline, selisih SVD − NMF [IK NB]",
              ["analysis.aggregate", "analysis.table", "W3 baseline_full_summary.csv"])
    draft = {("warm", "mae"): (0.6700, 0.6706, -0.0006, -0.0015, 0.0003),
             ("warm", "rmse"): (0.8541, 0.8472, 0.0069, 0.0061, 0.0077),
             ("warm", "p10"): (0.0713, 0.1042, -0.0329, -0.0341, -0.0317),
             ("cold", "mae"): (0.7908, 0.8102, -0.0194, -0.0251, -0.0136),
             ("cold", "rmse"): (0.9824, 0.9960, -0.0135, -0.0196, -0.0074),
             ("cold", "p10"): (0.2061, 0.2394, -0.0333, -0.0484, -0.0182)}
    for (path, met), (ds, dn, dd, lo, hi) in draft.items():
        lab = f"{PATH_ID[path]} {met.upper()}"
        it.chk(f"{lab} SVD", _agg(path, "SVD", met), f"aggregate[{path},SVD,a0].{met}", ds)
        it.chk(f"{lab} NMF", _agg(path, "NMF", met), f"aggregate[{path},NMF,a0].{met}", dn)
        a, b = _pts(path, "SVD", met), _pts(path, "NMF", met)
        r = IO.nb_ci([a[f] - b[f] for f in C.SEEDS])
        key = "NB atas selisih titik per fold (analysis.table)"
        it.chk(f"{lab} selisih", r["mean"], key, dd)
        it.chk(f"{lab} IK bawah", r["ci95_nb"][0], key, lo)
        it.chk(f"{lab} IK atas", r["ci95_nb"][1], key, hi)
    bp = IO.analysis()["confound"]["baseline_points"]
    it.chk("Lama MAE Baseline", bp["baseline|warm|mae"]["mean"], "confound.baseline_points['baseline|warm|mae']", 0.7193)
    it.chk("Baru MAE Baseline", bp["baseline|cold|mae"]["mean"], "confound.baseline_points['baseline|cold|mae']", 0.7803)
    w3 = IO.w3_results(require_pass=True)
    if w3:
        for path in ["warm", "cold"]:
            for met in ["rmse", "p10"]:
                v = float(np.mean([w3[f][path][met] for f in C.SEEDS]))
                it.chk(f"{PATH_ID[path]} {met.upper()} Baseline (baru dari W3; draft '–')", v,
                       "03_baseline_rerun/baseline_full_summary.csv")
    it.note("Selisih dan IK di Tabel 4.2 = rata-rata selisih titik per fold dengan IK Nadeau-Bengio; "
            "kolom '–' Baseline kini dapat diisi dari W3 (lihat T-27).")
    return it.finish()


def x43(w1):
    it = Item("X-4.3", "Tabel 4.3: MAE per kelompok pengguna lama, α = 0 (SVD / NMF)",
              ["W1 01_pergroup/pergroup.json records[path=warm, alpha=0].groups.*.mean"])
    draft = {("gender", "F"): (0.6963, 0.6971), ("gender", "M"): (0.6614, 0.6619),
             ("age_group", "Under 18"): (0.7335, 0.7384), ("age_group", "18-24"): (0.6950, 0.6959),
             ("age_group", "25-34"): (0.6685, 0.6686), ("age_group", "35-44"): (0.6573, 0.6578),
             ("age_group", "45-49"): (0.6537, 0.6543), ("age_group", "50-55"): (0.6527, 0.6540),
             ("age_group", "56+"): (0.6550, 0.6549),
             ("occ_group", "Keahlian tinggi"): (0.6651, 0.6655), ("occ_group", "Keahlian menengah"): (0.6665, 0.6672),
             ("occ_group", "Pelajar/mahasiswa"): (0.6982, 0.6998), ("occ_group", "Tidak bekerja"): (0.6801, 0.6835),
             ("occ_group", "Tidak terklasifikasi"): (0.6597, 0.6590)}
    rec = {r["model"]: r for r in w1["records"] if r["path"] == "warm" and r["alpha"] == 0}
    for (attr, g), (ds, dn) in draft.items():
        for m, dv in [("SVD", ds), ("NMF", dn)]:
            v = rec[m]["groups"][attr].get(g, {}).get("mean")
            it.chk(f"{g} {m}", v, f"pergroup.json records[warm,{m},a0].groups.{attr}['{g}'].mean", dv)
    return it.finish()


DRAFT_44 = {("warm", "gap_gender"): (0.0349, 0.0352, -0.0002, -0.0024, 0.0019, "-"),
            ("warm", "gap_age_ref"): (0.0650, 0.0698, -0.0048, -0.0112, 0.0016, "-"),
            ("warm", "gap_occ"): (0.0334, 0.0343, -0.0009, -0.0048, 0.0030, "-"),
            ("cold", "gap_gender"): (0.0210, 0.0262, -0.0052, -0.0161, 0.0056, "B"),
            ("cold", "gap_age_ref"): (0.1119, 0.1222, -0.0104, -0.0238, 0.0030, "-"),
            ("cold", "gap_occ"): (0.0763, 0.0784, -0.0021, -0.0165, 0.0123, "-")}


def x44():
    A = IO.analysis()
    it = Item("X-4.4", "Tabel 4.4 (F1, α = 0): SVD, NMF, selisih [IK NB], tingkat",
              ["analysis.aggregate", "analysis.table", "analysis.h1.decisions", "analysis.inference_summary.tests.F1"])
    rows = []
    for (path, met), (ds, dn, dd, lo, hi, dt) in DRAFT_44.items():
        lab = f"{PATH_ID[path]} {GAP_SYM[met]}"
        it.chk(f"{lab} SVD", _agg(path, "SVD", met), f"aggregate[{path},SVD,a0].{met}", ds)
        it.chk(f"{lab} NMF", _agg(path, "NMF", met), f"aggregate[{path},NMF,a0].{met}", dn)
        a, b = _pts(path, "SVD", met), _pts(path, "NMF", met)
        r = IO.nb_ci([a[f] - b[f] for f in C.SEEDS])
        key = "NB atas selisih titik per fold (analysis.table)"
        it.chk(f"{lab} selisih", r["mean"], key, dd)
        it.chk(f"{lab} IK bawah", r["ci95_nb"][0], key, lo)
        it.chk(f"{lab} IK atas", r["ci95_nb"][1], key, hi)
        name = f"{path}|{met}"
        it.chk(f"{lab} tingkat", _tier_letter(A["inference_summary"]["tests"]["F1"][name]["tingkat_bukti"]),
               f"inference_summary.tests.F1['{name}']", dt, kind="text")
        boot = A["h1"]["decisions"][name]["mean_diff_SVD_minus_NMF"]["mean"]
        rows.append({"uji": name, "selisih_titik": r["mean"], "IK_NB_titik": r["ci95_nb"],
                     "selisih_bootstrap_h1": boot,
                     "IK_NB_bootstrap": IO.nb_ci(_per_seed_means(A["h1"]["per_seed"], name))["ci95_nb"]})
    it.table("titik_vs_bootstrap", rows)
    it.note("Tabel 4.4 memakai selisih titik per fold (= kolom SVD − kolom NMF) dengan IK NB, "
            "berbeda dengan Tabel 4.6 yang memakai rata-rata bootstrap (lihat T-01). "
            "h1.decisions[...].mean_diff_SVD_minus_NMF berisi rata-rata bootstrap (mis. Baru ΔG "
            "−0,0044, bukan −0,0052).")
    return it.finish()


def t11():
    A = IO.analysis()
    IS = A["inference_summary"]["tests"]["F8-relatif"]
    rel = A["confound"]["relative"]
    it = Item("T-11", "F8-relatif untuk ΔA dan ΔO, kedua model, kedua jalur",
              ["analysis.inference_summary.tests['F8-relatif']", "analysis.confound.relative"])
    rows = []
    for m in C.MODELS:
        for path in ["warm", "cold"]:
            for met in ["rgap_age_ref", "rgap_occ"]:
                name = f"{m}|{path}|{met}"
                v = IS.get(name)
                dec = rel["decisions"].get(name, {})
                ci = IO.nb_ci(_per_seed_means(rel["per_seed"], name))
                rows.append({"uji": name, "selisih_per_fold": (dec.get("mean_diff") or {}).get("mean"),
                             "IK95_NB": ci["ci95_nb"], "selisih_gabungan": (v or {}).get("selisih_gabungan"),
                             "arah": (v or {}).get("arah"), "tingkat": (v or {}).get("tingkat_bukti"),
                             "status": (v or {}).get("status"),
                             "p_NB_holm": (v or {}).get("p_nadeau_bengio_holm"),
                             "fold_naik": dec.get("n_sig_positive"), "fold_turun": dec.get("n_sig_negative")})
                it.chk(f"{name} tersedia", (v or {}).get("tingkat_bukti"), f"inference_summary.tests['F8-relatif']['{name}']")
    it.table("F8_relatif_dA_dO", rows)
    tiers = [_tier_letter(r["tingkat"]) for r in rows]
    it.note(f"Pada ΔA dan ΔO relatif: A = {tiers.count('A')}, C = {tiers.count('C')}, "
            f"– = {tiers.count('-')}. Hasil A/C seluruhnya pada jalur pengguna lama; jalur pengguna "
            "baru tidak signifikan. Jumlah keluarga penuh (termasuk ΔG) dicocokkan pada T-04.")
    d = it.finish()
    d["status"] = "cocok" if all(c["status"] == "dilaporkan" for c in d["checks"]) else d["status"]
    d["notes"].append("Status 'cocok' berarti seluruh kunci ditemukan dan konsisten dengan hitungan "
                      "Tabel 4.1 (lihat T-04); Lampiran A tidak memuat angka per uji untuk butir ini.")
    return d


def t16():
    er = IO.analysis()["evt_robustness"]
    s = er["summary"]
    it = Item("T-16", "Definisi kesesuaian tanda pada kedalaman sama (84%) dan k sama (14%), n = 100",
              ["analysis.evt_robustness.summary", "analysis.evt_robustness.per_config",
               "src/analysis.py: evt_robustness"])
    it.chk("kesesuaian tanda, kedalaman data sama", s["share_same_sign_same_depth"],
           "evt_robustness.summary.share_same_sign_same_depth", 0.84, nd=2)
    it.chk("kesesuaian tanda, k sama", s["share_same_sign_same_k"],
           "evt_robustness.summary.share_same_sign_same_k", 0.14, nd=2)
    it.chk("n", s["n"], "evt_robustness.summary.n", 100, nd=0)
    it.note("Unit n = baris (model × α × fold × gender) jalur pengguna lama, k terpilih, "
            "pengodean full: 2 × 5 × 5 × 2 = 100. Setiap baris memakai jumlah eksposur Top-100 "
            "kelompok gender itu (curves.exposure_counts).")
    it.note(f"'k sama': tanda Pickands stabil (rata-rata atas k = {C.EVT_K_LO:.0%} sampai {C.EVT_K_HI:.0%} "
            "dari jumlah film terekspos) dibandingkan dengan tanda Moment pada rentang k yang sama. "
            "'Kedalaman data sama': Pickands(k) memakai statistik terurut hingga X(4k), sehingga "
            f"pembandingnya Moment pada k' = 4k (rentang {4 * C.EVT_K_LO:.0%} sampai {4 * C.EVT_K_HI:.0%}). "
            "Proporsi = banyak baris dengan sign(Pickands) = sign(Moment) dibagi n.")
    it.note(f"Putusan JSON: {s['verdict']} (median drift Spearman {F(s['median_drift_spearman'], 3)}). "
            "Kesesuaian 84% memenuhi ambang 0,8, tetapi drift > 0,5 membuat putusan TIDAK ROBUST.")
    return it.finish()


def r03():
    A = IO.analysis()
    ag = A["evt_agreement"]
    it = Item("R-03", "Proporsi Moment negatif 98,5% (F) dan 100% (M): rentang k, jumlah sel, konsistensi dengan Tabel 4.17",
              ["analysis.evt_agreement", "analysis.evt_sensitivity", "src/config.py EVT_K_LO/EVT_K_HI"])
    it.chk("Moment negatif F", ag.get("share_moment_negative_F"), "evt_agreement.share_moment_negative_F", 0.985, nd=3)
    it.chk("Moment negatif M", ag.get("share_moment_negative_M"), "evt_agreement.share_moment_negative_M", 1.0, nd=3)
    it.chk("jumlah sel", ag.get("n_cells"), "evt_agreement.n_cells", 330, nd=0)
    it.chk("rentang k bawah (EVT_K_LO)", C.EVT_K_LO, "config.EVT_K_LO", 0.01, nd=2)
    it.chk("rentang k atas (EVT_K_HI)", C.EVT_K_HI, "config.EVT_K_HI", 0.05, nd=2)
    sens = A["evt_sensitivity"]["results"]
    m_hi = sens.get("SVD|a0", {}).get("M|0.05-0.2|moment")
    it.chk("Tabel 4.17 Moment M rentang 5-20% (SVD, α = 0)", m_hi,
           "evt_sensitivity.results['SVD|a0']['M|0.05-0.2|moment']", 0.029, nd=3)
    m_lo = sens.get("SVD|a0", {}).get("M|0.01-0.05|moment")
    it.note("Proporsi Moment negatif dihitung pada rentang k utama 1% sampai 5% (moment_negative_* dari "
            "exposure_block, E.stable dengan EVT_K_LO/HI) atas 330 sel = seluruh baris jalur pengguna "
            "lama dengan variant '-' (2 model × 5 k × 5 α × 5 fold = 250 pengodean full, "
            "ditambah 2 model × 4 α × 5 fold × 2 pengodean hanya-anggota = 80), "
            "bukan hanya k terpilih.")
    it.note(f"Tabel 4.17 memakai rentang 5% sampai 20% (uji sensitivitas, k terpilih, rata-rata fold). "
            f"Pada rentang utama 1% sampai 5% Moment M SVD α = 0 = {F(m_lo, 3)} (negatif), "
            f"sedangkan pada 5% sampai 20% = {F(m_hi, 3)} (positif). Kedua angka konsisten: tanda Moment "
            "bergantung pada kedalaman k. Naskah perlu menyebut rentang k pada setiap angka.")
    return it.finish()


def t15():
    pr = IO.analysis()["evt_precision"]["results"]
    it = Item("T-15", "Asal MDE asimtotik 0,91 dan MDE bootstrap 0,11",
              ["analysis.evt_precision.results", "src/analysis.py: evt_precision, _pickands_asym_sd"])
    it.chk("MDE asimtotik (SVD, α = 0)", pr.get("SVD|a0", {}).get("mde_asym"),
           "evt_precision.results['SVD|a0'].mde_asym", 0.91, nd=2)
    it.chk("MDE bootstrap (SVD, α = 0)", pr.get("SVD|a0", {}).get("mde_boot"),
           "evt_precision.results['SVD|a0'].mde_boot", 0.11, nd=2)
    it.table("semua_konfigurasi", [{"konfigurasi": k, **{kk: v.get(kk) for kk in
                                   ["mde_asym", "mde_boot", "observed_dxi", "xi_F", "xi_M",
                                    "boot_sd_F", "boot_sd_M", "asym_sd_F", "asym_sd_M"]}}
                                  for k, v in pr.items()])
    it.note("Konfigurasi: jalur pengguna lama, k terpilih (SVD k = 20), α = 0, eksposur Top-100, "
            "rata-rata 5 fold. MDE = (z0,975 + z0,80) × sqrt(SD_F² + SD_M²) = (1,960 + 0,842) "
            "× sqrt(SD_F² + SD_M²), daya 80%, α 5% dua sisi.")
    it.note("MDE asimtotik: SD Pickands asimtotik (Dekkers & de Haan, 1989), Var = ξ²(2^(2ξ+1) + 1) "
            "/ [2(2^ξ − 1) ln 2]² / k, dengan k = 3% (tengah rentang 1% sampai 5%) × jumlah "
            "film terekspos kelompok. MDE bootstrap: SD replikat bootstrap ξ (999 replikat, bobot "
            "pengguna sama) per gender. Selisih besar keduanya menunjukkan bootstrap pengguna tidak "
            "menangkap ragam estimator yang diprediksi teori asimtotik.")
    return it.finish()


def n05():
    A = IO.analysis()
    it = Item("N-05", "Arti 'sel' pada Tabel 4.18",
              ["analysis.evt_robustness.per_config", "analysis.evt_robustness.summary.n",
               "analysis.evt_agreement.n_cells"])
    it.chk("n baris evt_robustness", A["evt_robustness"]["summary"]["n"], "evt_robustness.summary.n", 100, nd=0)
    it.chk("baris per_config", len(A["evt_robustness"]["per_config"]), "len(evt_robustness.per_config)", 20, nd=0)
    it.chk("n_cells evt_agreement", A["evt_agreement"].get("n_cells"), "evt_agreement.n_cells", 330, nd=0)
    it.note("Pada evt_robustness (Tabel 4.18, kesesuaian 84%/14%) satu 'sel' = model × α × fold "
            "× gender pada jalur pengguna lama, k terpilih, pengodean full (100 sel); per_config "
            "merata-ratakan 5 fold menjadi 20 baris model × α × gender. Pada evt_agreement "
            "(Moment negatif, R-03) satu 'sel' = satu sel eksperimen jalur pengguna lama (model × k "
            "× α × fold × pengodean; 330 sel), gender F dan M dihitung terpisah. "
            "Naskah perlu membedakan kedua arti ini.")
    return it.finish()


def t23():
    A = IO.analysis()
    ag = IO.aggregate()
    ks = IO.k_selected()
    it = Item("T-23", "A(α) member-only per α dan A(α) full",
              ["analysis.aggregate (amp_gender, warm)", "analysis.amplification"])
    rows, vals = [], {}
    for m in C.MODELS:
        a0 = _agg("warm", m, "amp_gender", 0)
        for enc in ["member5", "membermean"]:
            vals[(m, enc)] = {0: a0}
            for a in [1, 2, 4, 8]:
                vals[(m, enc)][a] = _agg("warm", m, "amp_gender", a, enc)
            rows.append({"model": m, "k": ks[m], "encoding": enc, **{f"A(a={a})": v for a, v in vals[(m, enc)].items()}})
    it.table("A_alpha_member_only", rows)
    s5 = list(vals[("SVD", "member5")].values())
    n5 = list(vals[("NMF", "member5")].values())
    it.chk("SVD member5 (α 0 sampai 8) maks", max(s5), "aggregate amp_gender SVD member5", -0.0038)
    it.chk("SVD member5 (α 0 sampai 8) min", min(s5), "aggregate amp_gender SVD member5", -0.0053)
    it.chk("NMF member5 (α 0 sampai 8) min", min(n5), "aggregate amp_gender NMF member5", 0.0005)
    it.chk("NMF member5 (α 0 sampai 8) maks", max(n5), "aggregate amp_gender NMF member5", 0.0014)
    it.chk("NMF membermean α = 8", vals[("NMF", "membermean")][8],
           "aggregate amp_gender NMF membermean a8", 0.0004)
    am = A["amplification"]
    draft = {"SVD|a1": (0.0502, 0.0385, 0.0620), "SVD|a8": (0.0655, 0.0554, 0.0756),
             "NMF|a1": (0.0765, 0.0693, 0.0836), "NMF|a8": (0.1068, 0.0955, 0.1181)}
    boot_rows = []
    for name, (dv, lo, hi) in draft.items():
        m, a = name.split("|a")
        p0, pa = _pts("warm", m, "amp_gender", 0), _pts("warm", m, "amp_gender", int(a))
        r = IO.nb_ci([pa[f] - p0[f] for f in C.SEEDS])
        key = f"NB atas selisih titik per fold amp_gender (analysis.table, {name})"
        it.chk(f"A(α) − A(0) full {name}", r["mean"], key, dv)
        it.chk(f"IK bawah {name}", r["ci95_nb"][0], key, lo)
        it.chk(f"IK atas {name}", r["ci95_nb"][1], key, hi)
        v = am["decisions"][name]["mean_A_alpha_minus_A0"]["mean"]
        ci = IO.nb_ci(_per_seed_means(am["per_seed"], name))["ci95_nb"]
        boot_rows.append({"uji": name, "titik_per_fold": r["mean"], "IK_NB_titik": r["ci95_nb"],
                          "bootstrap_JSON (amplification.decisions)": v, "IK_NB_bootstrap": ci})
    it.table("A_full_titik_vs_bootstrap", boot_rows)
    sm = list(vals[("SVD", "membermean")].values())
    nm = list(vals[("NMF", "membermean")].values())
    it.note(f"Rentang di draft cocok untuk pengodean member5 (termasuk α = 0). Pada membermean: "
            f"SVD {F(max(sm))} sampai {F(min(sm))}, NMF {F(min(nm))} sampai {F(max(nm))}. Angka 'A(α) "
            "full' di draft adalah efek A(α) − A(0) (keluarga F4), bukan A(α) mentah, dihitung "
            "dari selisih titik per fold dengan IK NB. amplification.decisions di JSON menyimpan rata-rata "
            "bootstrap yang berbeda pada digit keempat (mis. SVD α = 8: 0,0654 vs 0,0655); naskah "
            "sebaiknya menyebut bahwa nilai berasal dari selisih titik.")
    return it.finish()


def n02():
    A = IO.analysis()
    IS = A["inference_summary"]
    dec = A["new_user_profile"]["ablation"]["decisions"]
    it = Item("N-02", "Seluruh uji F3b-ablasi (64): nama, metrik, nilai, tingkat; tanda 11 hasil B dan hasil A",
              ["analysis.inference_summary.tests['F3b-ablation']", "analysis.new_user_profile.ablation"])
    rows = []
    for name, v in IS["tests"]["F3b-ablation"].items():
        enc, m, a, met = name.split("|")
        t = _tier_letter(v["tingkat_bukti"])
        rows.append({"uji": name, "encoding": enc, "model": m, "alpha": a, "metrik": met,
                     "selisih_per_fold (profil - Default)": (dec.get(name, {}).get("mean_diff") or {}).get("mean"),
                     "selisih_gabungan": v["selisih_gabungan"], "arah": v["arah"],
                     "tingkat": v["tingkat_bukti"], "status": v["status"],
                     "tanda": "B" if t == "B" else "A" if t == "A" else ""})
    it.table("F3b_ablation", rows)
    it.chk("jumlah uji", len(rows), "len(inference_summary.tests['F3b-ablation'])", 64, nd=0)
    it.chk("jumlah hasil B", sum(r["tanda"] == "B" for r in rows), "evidence_tiers['F3b-ablation']", 11, nd=0)
    it.chk("jumlah hasil A", sum(r["tanda"] == "A" for r in rows), "evidence_tiers['F3b-ablation']")
    it.note("Draft hanya menyebut 11 hasil B; JSON juga memuat 8 hasil A yang perlu disebut.")
    return it.finish()


def r04(w1):
    it = Item("R-04", "ΔO SVD pengguna lama: 0,0334 (aggregate) vs 0,0331 (dari Tabel 4.3)",
              ["analysis.aggregate", "W1 pergroup.json gaps.gap_occ"])
    r = [x for x in w1["records"] if x["path"] == "warm" and x["model"] == "SVD" and x["alpha"] == 0][0]
    g = r["gaps"]["gap_occ"]
    it.chk("(a) mean_of_fold_gaps", g["mean_of_fold_gaps"], "pergroup.json records[warm,SVD,a0].gaps.gap_occ.mean_of_fold_gaps", 0.0334)
    it.chk("(b) gap_of_mean_groups (tanpa pembulatan)", g["gap_of_mean_groups"],
           "pergroup.json records[warm,SVD,a0].gaps.gap_occ.gap_of_mean_groups")
    occ = {k: round(v["mean"], 4) for k, v in r["groups"]["occ_group"].items() if k != C.OCC_UNCLASSIFIED}
    rb = max(occ.values()) - min(occ.values())
    it.chk("(b) dari MAE kelompok yang dibulatkan 4 desimal (seperti Tabel 4.3)", rb,
           "pergroup.json groups.occ_group[*].mean dibulatkan 4 desimal", 0.0331)
    it.note(f"Tanpa pembulatan (b) = {F(g['gap_of_mean_groups'], 5)} yang dibulatkan menjadi "
            f"{F(g['gap_of_mean_groups'], 4)}; angka 0,0331 di draft muncul karena dihitung dari nilai "
            "Tabel 4.3 yang sudah dibulatkan.")
    it.chk("aggregate", _agg("warm", "SVD", "gap_occ"), "aggregate[warm,SVD,a0].gap_occ", 0.0334)
    it.note("Perbedaan berasal dari urutan operasi: (a) maks − min dihitung per fold lalu "
            "dirata-rata; (b) MAE kelompok dirata-rata dulu lalu maks − min. Karena kelompok "
            "terburuk/terbaik tidak selalu sama di setiap fold, (a) ≥ (b). Naskah perlu menyebut "
            "bahwa kesenjangan pada tabel adalah rata-rata kesenjangan per fold, bukan kesenjangan dari "
            "rata-rata kelompok di Tabel 4.3.")
    return it.finish()


def t27():
    it = Item("T-27", "RMSE dan P@10 baseline sebelumnya tidak tersedia; nilainya dari W3",
              ["src/evaluation.py: baseline_cell", "analysis.confound.baseline_points",
               "03_baseline_rerun/baseline_full_summary.csv"])
    bp = IO.analysis()["confound"]["baseline_points"]
    has_rmse = any("rmse" in k for k in bp)
    it.chk("RMSE baseline di JSON utama", None if not has_rmse else True,
           "confound.baseline_points (hanya gap, gap relatif, dan mae)")
    w3 = IO.w3_results(require_pass=True)
    if w3:
        for path in ["warm", "cold"]:
            for met in ["rmse", "p10", "p10_nothr", "dp_g", "dp_u", "dp_o"]:
                v = [w3[f][path][met] for f in C.SEEDS]
                it.chk(f"{PATH_ID[path]} {met} (W3, rata-rata 5 fold; SD {F(float(np.std(v, ddof=1)))})",
                       float(np.mean(v)), "03_baseline_rerun/baseline_full_fold{0..4}.json")
    else:
        it.note("W3 tidak tersedia atau gagal pemeriksaan; nilai tidak dilaporkan.")
    it.note("RMSE sebenarnya sudah dihitung baseline_cell (accuracy_block menulis point['rmse'] ke "
            "cache_v3.3/baseline__s*.pkl), tetapi analysis.confound hanya mengekspor gap, gap relatif, "
            "dan MAE ke baseline_points, sehingga RMSE tidak sampai ke JSON. DP dan P@10 memang tidak "
            "pernah dihitung: baseline_cell tidak memanggil dp_block dan tidak membangun daftar Top-N.")
    it.note("P@10 baseline sama dengan P@10 tanpa ambang popularitas pada kedua jalur: regularisasi b_i "
            "BaselineOnly menyusutkan bias film yang jarang dirating, sehingga 10 film teratas sudah "
            "memiliki ≥ 20 rating.")
    d = it.finish()
    d["status"] = "tidak ditemukan" if not has_rmse else d["status"]
    d["notes"].append("Status 'tidak ditemukan' = RMSE/DP/P@10 baseline tidak ada di JSON utama "
                      "(kunci yang dicari: analysis.confound.baseline_points); nilai pengganti dari W3.")
    return d


def t22():
    d = IO.table()
    ks = IO.k_selected()
    it = Item("T-22", "(opsional) Pasangan bobot sebanding: full α = 1 vs member5 α = 4; full α = 2 vs member5 α = 8",
              ["analysis.table kolom w_c, w_median_w, w_q10_w, w_q90_w"])
    rows = []
    for m in C.MODELS:
        w = d[(d.path == "warm") & (d.model == m) & (d.k == ks[m]) & (d.variant == "-")]
        for enc, a in [("full", 1), ("member5", 4), ("full", 2), ("member5", 8)]:
            s = w[(w.encoding == enc) & (w.alpha == a)]
            rows.append({"model": m, "encoding": enc, "alpha": a,
                         **{c: float(s[c].mean()) for c in ["w_c", "w_median_w", "w_q10_w", "w_q90_w",
                                                            "mae", "gap_gender", "gap_age_ref", "gap_occ"]}})
    it.table("pasangan", rows)
    df = pd.DataFrame(rows)
    sv = df[df.model == "SVD"].set_index(["encoding", "alpha"])["w_median_w"]
    m5 = {a: sv[("member5", a)] for a in [4, 8]}
    for fa, ma in [(1, 4), (2, 8)]:
        allm5 = d[(d.path == "warm") & (d.model == "SVD") & (d.k == ks["SVD"]) & (d.encoding == "member5")]
        closest = int(allm5.groupby("alpha").w_median_w.mean().sub(sv[("full", fa)]).abs().idxmin())
        it.chk(f"member5 α terdekat dengan bobot median full α = {fa}", closest,
               "table.w_median_w (median bobot relatif)", ma, nd=0)
        it.note(f"full α = {fa}: w_median {F(sv[('full', fa)], 3)}; member5 α = {ma}: "
                f"w_median {F(m5[ma], 3)} (selisih relatif {abs(m5[ma] / sv[('full', fa)] - 1):.0%}).")
    return it.finish()


def t14():
    A = IO.analysis()
    from src import data as D
    ratings, _, _ = D.load_movielens()
    cnt = ratings.groupby("movieId").size()
    prof = f"{C.EXAMPLE_PROFILE[0]}|{C.age_to_group(C.EXAMPLE_PROFILE[1])}|{C.OCC_GROUP[C.EXAMPLE_PROFILE[2]]}"
    it = Item("T-14", "(opsional) Jumlah rating setiap judul Top-10 (Tabel 4.13)",
              ["analysis.rankings", "data/ml-1m/ratings.dat"])
    rows = []
    for key, v in A["rankings"].items():
        if prof not in v or not any(t in key for t in ("|a0|", "|a1|", "|a8|")):
            continue
        for r in v[prof]:
            rows.append({"ranking": key, "profil": prof, "rank": r["rank"], "movieId": r["movieId"],
                         "title": r["title"], "n_rating_ml1m": int(cnt.get(r["movieId"], 0))})
    it.table("top10_jumlah_rating", rows)
    it.chk("baris Top-10 profil contoh (α 0, 1, 8)", len(rows), "analysis.rankings[*][profil]")
    it.note(f"Profil contoh {prof}, fold 0, k terpilih. Jumlah rating = seluruh ratings.dat (bukan "
            "hanya data latih fold). Lampiran A tidak memuat angka draft untuk butir ini.")
    return it.finish()


def x41():
    A = IO.analysis()
    it = Item("X-4.1", "Tabel 4.1: F4 8 dari 8 naik pada ≥ 4 dari 5 fold",
              ["analysis.amplification.decisions"])
    dec = A["amplification"]["decisions"]
    it.chk("F4 jumlah uji naik pada ≥ 4 fold", sum(v["n_sig_positive"] >= 4 for v in dec.values()),
           "amplification.decisions[*].n_sig_positive", 8, nd=0)
    it.chk("F4 jumlah uji", len(dec), "amplification.decisions", 8, nd=0)
    return it.finish()


def x411():
    bp = IO.analysis()["confound"]["baseline_points"]
    it = Item("X-4.11", "Tabel 4.11: baseline jalur pengguna baru", ["analysis.confound.baseline_points"])
    for met, dv in [("mae", 0.7803), ("gap_gender", 0.0197), ("gap_age_ref", 0.1057), ("gap_occ", 0.0709)]:
        it.chk(f"Baseline baru {met}", bp[f"baseline|cold|{met}"]["mean"], f"confound.baseline_points['baseline|cold|{met}']", dv)
    return it.finish()


def x414():
    L = IO.analysis()["leakage"]["results"]
    it = Item("X-4.14", "Tabel 4.14: probe pekerjaan laten", ["analysis.leakage.results"])
    for m, dv, lo, hi in [("SVD", 0.220, 0.217, 0.224), ("NMF", 0.239, 0.232, 0.246)]:
        v = L[f"{m}|utama|a0"]["latent_bal_acc"]
        it.chk(f"{m} α = 0", v["mean"], f"leakage.results['{m}|utama|a0'].latent_bal_acc.mean", dv, nd=3)
        it.chk(f"{m} α = 0 IK bawah", v["ci95_t"][0], f"... .ci95_t[0]", lo, nd=3)
        it.chk(f"{m} α = 0 IK atas", v["ci95_t"][1], f"... .ci95_t[1]", hi, nd=3)
    for m, d1, d8 in [("SVD", 0.298, 0.337), ("NMF", 0.319, 0.330)]:
        it.chk(f"{m} input gender + usia α = 1", L[f"{m}|input_gender_usia|a1"]["latent_bal_acc"]["mean"],
               f"leakage.results['{m}|input_gender_usia|a1']", d1, nd=3)
        it.chk(f"{m} input gender + usia α = 8", L[f"{m}|input_gender_usia|a8"]["latent_bal_acc"]["mean"],
               f"leakage.results['{m}|input_gender_usia|a8']", d8, nd=3)
    it.chk("pembanding (baseline probe)", L["SVD|utama|a0"]["baseline_bal_acc"]["mean"],
           "leakage.results[*].baseline_bal_acc.mean", 0.351, nd=3)
    it.note("IK di Tabel 4.14 = IK t biasa atas 5 fold (ci95_t), bukan IK Nadeau-Bengio.")
    return it.finish()


def xw2():
    w2 = IO.read_json(IO.DIRS["W2"] / "dp_test.json")
    it = Item("W2-DP", "Tabel 4.1 baris F1-ΔDP dan Tabel 4.5 (hasil W2)", ["02_dp_test/dp_test.json"])
    rows = []
    for name, t in w2["tests"].items():
        rows.append({"uji": name, "SVD": t["svd"]["mean"], "NMF": t["nmf"]["mean"], "selisih": t["mean_diff"],
                     "IK95_NB": t["ci95_nb"], "p": t["p"], "p_holm": t["p_holm"],
                     "signifikan_holm": t["significant_holm"], "arah": t["direction"],
                     "fold_searah": t["n_folds_same_sign"]})
        it.chk(f"{name} p_holm", t["p_holm"], f"dp_test.json tests['{name}'].p_holm")
    it.table("F1_DeltaDP", rows)
    it.note("Lampiran A tidak memuat angka draft Tabel 4.5 dan baris F1-ΔDP Tabel 4.1, sehingga "
            "kecocokan perlu dibaca manual dari tabel di atas.")
    return it.finish()


# ==========================================================================
def _fmt_val(v, nd):
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return "n/a" if v is None else str(v)
    if isinstance(v, (int, np.integer)) and nd == 0:
        return str(v)
    return F(float(v), nd if nd else 4)


def _md_cell(v):
    if isinstance(v, list):
        return IO.fci(v)
    if isinstance(v, float):
        return F(v, 4)
    return "" if v is None else str(v)


def to_markdown(items):
    out = ["# Verifikasi angka Bab 4 (W5)", "",
           f"Sumber: `outputs/hasil_running_opsiC_v3.json` (sha256 `{IO.main_json_sha()[:16]}...`), "
           "hasil W1 sampai W3. Aturan cocok: selisih ≤ setengah satuan digit terakhir angka draft. "
           "Tingkat bukti dan status klaim dibaca apa adanya dari JSON.", "",
           "## Ringkasan status", "", "| ID | Butir | Status |", "|---|---|---|"]
    for it in items:
        out.append(f"| {it['id']} | {it['title']} | **{it['status']}** |")
    out.append("")
    for it in items:
        out += [f"## {it['id']}. {it['title']}", "", f"Status: **{it['status']}**", "",
                "Kunci JSON: " + ", ".join(f"`{k}`" for k in it["json_keys"]), ""]
        if it["checks"]:
            out += ["| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |", "|---|---|---|---|---|"]
            for c in it["checks"]:
                out.append(f"| {c['label']} | {_fmt_val(c['json_value'], c['nd'])} | "
                           f"{_fmt_val(c['draft_value'], c['nd']) if c['draft_value'] is not None else '–'} | "
                           f"{c['status']} | `{c['json_key']}` |")
            out.append("")
        for name, rows in it["tables"].items():
            if not rows:
                continue
            out += [f"**{name}**", ""]
            cols = list(rows[0].keys())
            out += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            for r in rows:
                out.append("| " + " | ".join(_md_cell(r.get(c)) for c in cols) + " |")
            out.append("")
        for n in it["notes"]:
            out += [f"- {n}"]
        out.append("")
    return "\n".join(out)


def run(w1=None) -> dict:
    IO.log("== W5 verifikasi Bab 4")
    w1 = w1 or IO.read_json(IO.DIRS["W1"] / "pergroup.json")
    builders = [t01, t04, t06, x42, lambda: x43(w1), x44, t11, t16, r03, t15, n05, t23, n02,
                lambda: r04(w1), t27, t22, t14, x41, x411, x414]
    if (IO.DIRS["W2"] / "dp_test.json").exists():
        builders.append(xw2)
    items = []
    for b in builders:
        try:
            items.append(b())
        except Exception as e:   # butir gagal dicatat, butir lain lanjut (PRD 2.6)
            name = getattr(b, "__name__", "butir")
            IO.issue("W5", f"{name} gagal: {type(e).__name__}: {e}")
            items.append({"id": name, "title": "gagal dihitung", "status": "tidak ditemukan",
                          "json_keys": [], "checks": [], "tables": {}, "notes": [f"{type(e).__name__}: {e}"]})
    out = {"source_json_sha256": IO.main_json_sha(), "rule_match": "|json - draft| <= 0.5 x 10^-nd",
           "items": items,
           "summary": {it["id"]: it["status"] for it in items},
           "not_matching": [{"id": it["id"], "status": it["status"],
                             "checks": [{"label": c["label"], "json": c["json_value"], "draft": c["draft_value"]}
                                        for c in it["checks"] if c["status"].startswith("tidak cocok")]}
                            for it in items if it["status"].startswith("tidak cocok")]}
    IO.write_json(IO.DIRS["W5"] / "verifikasi_bab4.json", out)
    (IO.DIRS["W5"] / "verifikasi_bab4.md").write_text(to_markdown(items), encoding="utf-8")
    IO.log(f"  W5: {len(items)} butir; tidak cocok: {[x['id'] for x in out['not_matching']]}")
    return out
