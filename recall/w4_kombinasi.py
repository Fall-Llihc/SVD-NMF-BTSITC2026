"""
w4_kombinasi.py
===============
W4 (prioritas utama, permintaan pembimbing): perbandingan SVD dan NMF terhadap prediktor
baseline (BaselineOnly) untuk pengguna baru dengan Kombinasi 1, 2, dan 3 atribut input, metrik
MAE, DP, dan P@10. Juga jalur pengguna lama alpha = 0 terhadap baseline.

Agregasi per kombinasi: untuk setiap fold, kategori dalam satu tingkat kombinasi dirata-rata
dulu; sesudah itu rata-rata dan SD dihitung antar fold (SD = variasi antar fold).
Titik alpha = 0 setiap kategori memakai baris "default" (encoding full) karena tanpa pseudo-item
semua kategori identik; untuk member5 pun alpha = 0 memakai baris default/full.
Perbandingan model - baseline bersifat deskriptif (bukan keluarga Bab 3; tanpa Holm/tingkat).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from recall import io_utils as IO
from recall import style as ST
from src import config as C

METRICS = ["mae", "dp_g", "dp_u", "dp_o", "p10", "p10_nothr"]
LOWER_BETTER = {"mae": True, "dp_g": True, "dp_u": True, "dp_o": True, "p10": False,
                "p10_nothr": False}
ENCODINGS = ["full", "member5"]
POS_ALPHAS = [a for a in C.ALPHAS if a > 0]
LEVEL_MEAN = "rata-rata tingkat"
FIG = lambda name: IO.DIRS["W4"] / "figures" / name  # noqa: E731
TAB = lambda name: IO.DIRS["W4"] / "tables" / name   # noqa: E731


# ==========================================================================
# Data
# ==========================================================================
def baseline_per_fold(path: str) -> tuple:
    """{metric: {fold: nilai}} dan sumbernya. DP/P@10 hanya dari W3 yang lulus pemeriksaan."""
    w3 = IO.w3_results(require_pass=True)
    if w3:
        return ({m: {f: w3[f][path].get(m) for f in C.SEEDS} for m in METRICS + ["rmse"]},
                "W3 rerun (lulus pemeriksaan kewarasan)")
    out = {m: {f: None for f in C.SEEDS} for m in METRICS + ["rmse"]}
    for f in C.SEEDS:
        p = IO.cache_baseline(f)[path]["point"]
        out["mae"][f] = p.get("mae")
        out["rmse"][f] = p.get("rmse")
    return out, "cache_v3.3 (MAE dan RMSE saja; DP dan P@10 tidak tersedia)"


def build_long() -> tuple:
    d = IO.table()
    ksel = IO.k_selected()
    rows = []
    for enc in ENCODINGS:
        for m in C.MODELS:
            base = d[(d.path == "cold") & (d.model == m) & (d.k == ksel[m]) & (d.variant == "-")]
            dflt = base[(base.alpha == 0) & (base.scenario == "default") & (base.encoding == "full")]
            for lv, scs in IO.LEVEL_SCENARIOS.items():
                for sc in scs:
                    for _, r in dflt.iterrows():
                        rows.append({"encoding": enc, "kombinasi": lv, "scenario": sc, "model": m,
                                     "k": ksel[m], "alpha": 0, "fold": int(r.seed),
                                     "source_row": "cold|default|full|alpha0",
                                     **{x: r[x] for x in METRICS}})
                    for a in POS_ALPHAS:
                        sub = base[(base.alpha == a) & (base.scenario == sc) & (base.encoding == enc)]
                        if sub.seed.nunique() != len(C.SEEDS):
                            IO.issue("W4", f"{enc}/{m}/{sc}/a{a}: {sub.seed.nunique()} fold")
                        for _, r in sub.iterrows():
                            rows.append({"encoding": enc, "kombinasi": lv, "scenario": sc,
                                         "model": m, "k": ksel[m], "alpha": a, "fold": int(r.seed),
                                         "source_row": f"cold|{sc}|{enc}|alpha{a}",
                                         **{x: r[x] for x in METRICS}})
    bl, src = baseline_per_fold("cold")
    for f in C.SEEDS:
        rows.append({"encoding": "-", "kombinasi": None, "scenario": "-", "model": "BaselineOnly",
                     "k": None, "alpha": None, "fold": f, "source_row": src,
                     **{x: bl[x][f] for x in METRICS}})
    df = pd.DataFrame(rows)
    for x in METRICS:
        df[x] = pd.to_numeric(df[x], errors="coerce")
    df["kombinasi"] = df["kombinasi"].astype("Int64")
    df["alpha"] = df["alpha"].astype("Int64")
    df["k"] = df["k"].astype("Int64")
    return df, src


def level_fold_means(df: pd.DataFrame) -> pd.DataFrame:
    """Rata-rata kategori dalam satu tingkat kombinasi, per fold."""
    md = df[df.model != "BaselineOnly"]
    return (md.groupby(["encoding", "kombinasi", "model", "alpha", "fold"])[METRICS].mean()
            .reset_index())


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    md = df[df.model != "BaselineOnly"]
    rows = []
    def emit(keys, grp, scen):
        for met in METRICS:
            v = grp[met].dropna()
            rows.append({**keys, "scenario": scen, "metric": met,
                         "mean": float(v.mean()) if len(v) else None,
                         "sd": float(v.std(ddof=1)) if len(v) > 1 else None, "n_folds": int(len(v))})
    for (enc, lv, sc, m, a), grp in md.groupby(["encoding", "kombinasi", "scenario", "model", "alpha"]):
        emit({"encoding": enc, "kombinasi": int(lv), "model": m, "alpha": int(a)}, grp, sc)
    for (enc, lv, m, a), grp in level_fold_means(df).groupby(["encoding", "kombinasi", "model", "alpha"]):
        emit({"encoding": enc, "kombinasi": int(lv), "model": m, "alpha": int(a)}, grp, LEVEL_MEAN)
    bl = df[df.model == "BaselineOnly"]
    emit({"encoding": "-", "kombinasi": None, "model": "BaselineOnly", "alpha": None}, bl, "-")
    out = pd.DataFrame(rows)[["encoding", "kombinasi", "scenario", "model", "alpha", "metric",
                              "mean", "sd", "n_folds"]]
    out["kombinasi"] = out["kombinasi"].astype("Int64")
    out["alpha"] = out["alpha"].astype("Int64")
    return out


def vs_baseline(df: pd.DataFrame) -> pd.DataFrame:
    bl = df[df.model == "BaselineOnly"].set_index("fold")
    rows = []
    def emit(keys, grp, scen):
        g = grp.set_index("fold")
        for met in METRICS:
            d = [(f, g.at[f, met] - bl.at[f, met]) for f in g.index
                 if pd.notna(g.at[f, met]) and f in bl.index and pd.notna(bl.at[f, met])]
            vals = [x for _, x in d]
            ci = IO.nb_ci(vals)
            lb = LOWER_BETTER[met]
            rows.append({**keys, "scenario": scen, "metric": met, "n_folds": ci["n"],
                         "mean_diff": ci["mean"], "sd_diff": ci["sd"],
                         "ci95_nb_lo": ci["ci95_nb"][0], "ci95_nb_hi": ci["ci95_nb"][1],
                         "n_folds_model_better": int(sum((x < 0) if lb else (x > 0) for x in vals)),
                         "status": "deskriptif",
                         **{f"diff_fold{f}": dict(d).get(f) for f in C.SEEDS}})
    md = df[df.model != "BaselineOnly"]
    for (enc, lv, sc, m, a), grp in md.groupby(["encoding", "kombinasi", "scenario", "model", "alpha"]):
        emit({"encoding": enc, "kombinasi": int(lv), "model": m, "alpha": int(a)}, grp, sc)
    for (enc, lv, m, a), grp in level_fold_means(df).groupby(["encoding", "kombinasi", "model", "alpha"]):
        emit({"encoding": enc, "kombinasi": int(lv), "model": m, "alpha": int(a)}, grp, LEVEL_MEAN)
    out = pd.DataFrame(rows)
    out["note"] = ("selisih model - baseline per fold; IK 95% Nadeau-Bengio (faktor 1/5 + 1/4, df = 4); "
                   "bukan keluarga uji Bab 3, tanpa Holm dan tanpa tingkat bukti")
    return out


def warm_alpha0() -> tuple:
    d = IO.table()
    ksel = IO.k_selected()
    mets = ["mae", "rmse", "dp_g", "dp_u", "dp_o", "p10", "p10_nothr"]
    per = {}
    for m in C.MODELS:
        s = d[(d.path == "warm") & (d.model == m) & (d.k == ksel[m]) & (d.alpha == 0) &
              (d.encoding == "full") & (d.variant == "-")].set_index("seed")
        per[m] = {met: {int(f): float(v) for f, v in s[met].items()} for met in mets}
    bl, src = baseline_per_fold("warm")
    per["BaselineOnly"] = {met: {f: (None if bl[met][f] is None else float(bl[met][f]))
                                 for f in C.SEEDS} for met in mets}
    rows = []
    for m in ["BaselineOnly"] + C.MODELS:
        for met in mets:
            v = [per[m][met].get(f) for f in C.SEEDS]
            fin = [x for x in v if x is not None]
            row = {"model": m, "k": ksel.get(m), "metric": met,
                   "mean": float(np.mean(fin)) if fin else None,
                   "sd": float(np.std(fin, ddof=1)) if len(fin) > 1 else None,
                   **{f"fold{f}": x for f, x in zip(C.SEEDS, v)}}
            if m != "BaselineOnly":
                dd = [per[m][met][f] - per["BaselineOnly"][met][f] for f in C.SEEDS
                      if per["BaselineOnly"][met].get(f) is not None]
                ci = IO.nb_ci(dd)
                row.update(diff_vs_baseline=ci["mean"], ci95_nb_lo=ci["ci95_nb"][0],
                           ci95_nb_hi=ci["ci95_nb"][1], status="deskriptif")
            rows.append(row)
    return pd.DataFrame(rows), per, src


# ==========================================================================
# Grafik
# ==========================================================================
def _get(summ, enc, lv, sc, m, met):
    s = summ[(summ.encoding == enc) & (summ.kombinasi == lv) & (summ.scenario == sc) &
             (summ.model == m) & (summ.metric == met)].sort_values("alpha")
    s = s.set_index("alpha")
    return (np.array([s["mean"].get(a, np.nan) for a in C.ALPHAS], float),
            np.array([s["sd"].get(a, np.nan) for a in C.ALPHAS], float))


def _baseline(summ, met):
    s = summ[(summ.model == "BaselineOnly") & (summ.metric == met)]
    if s.empty or pd.isna(s["mean"].iloc[0]):
        return None, None
    return float(s["mean"].iloc[0]), float(s["sd"].iloc[0] or 0.0)


def _line_panel(ax, summ, enc, lv, met, legend_cats: bool):
    x0 = np.arange(len(C.ALPHAS), dtype=float)
    for sc in IO.LEVEL_SCENARIOS[lv]:
        ls, mk = ST.CAT_STYLE[sc]
        for m in C.MODELS:
            mu, sd = _get(summ, enc, lv, sc, m, met)
            x = x0 + ST.MODEL_DX[m]
            ax.fill_between(x, mu - sd, mu + sd, color=ST.COLORS[m], alpha=0.10, lw=0, zorder=1)
            ax.plot(x, mu, color=ST.COLORS[m], ls=ls, marker=mk, lw=1.2, ms=3.4, zorder=3,
                    mec="white", mew=0.4)
    bm, bs = _baseline(summ, met)
    if bm is not None:
        ax.axhspan(bm - bs, bm + bs, color=ST.COLORS["BaselineOnly"], alpha=0.10, lw=0, zorder=0)
        ax.axhline(bm, color=ST.COLORS["BaselineOnly"], ls=(0, (4, 2.5)), lw=1.1, zorder=2)
    else:
        ax.text(0.98, 0.03, "baseline tidak tersedia", transform=ax.transAxes, ha="right",
                va="bottom", fontsize=6.5, color=ST.COLORS["BaselineOnly"])
    ax.set_xticks(x0)
    ax.set_xticklabels([str(a) for a in C.ALPHAS])
    ax.set_xlim(-0.35, len(C.ALPHAS) - 0.65)
    ST.comma_axis(ax)
    if legend_cats:
        h = [Line2D([0], [0], color="#333333", ls=ST.CAT_STYLE[sc][0], marker=ST.CAT_STYLE[sc][1],
                    lw=1.1, ms=3.4, label=ST.CAT_LABEL[sc]) for sc in IO.LEVEL_SCENARIOS[lv]]
        ax.legend(handles=h, loc="best", fontsize=6.4, frameon=True, framealpha=0.85,
                  edgecolor="#cccccc", handlelength=2.6, borderpad=0.4)


def _model_legend(fig, ksel, has_baseline=True, ncol=4, y=-0.01):
    h = [Line2D([0], [0], color=ST.COLORS[m], lw=1.6, label=f"{m} (k = {ksel[m]})")
         for m in C.MODELS]
    if has_baseline:
        h.append(Line2D([0], [0], color=ST.COLORS["BaselineOnly"], ls=(0, (4, 2.5)), lw=1.2,
                        label=ST.BASELINE_LABEL))
    h.append(Patch(facecolor="#999999", alpha=0.25, label="pita ±1 SD antar fold"))
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, frameon=False,
               title=ST.NOTE, title_fontsize=6.6)


def fig_lines(summ, enc, metric_rows, name, ksel):
    nr = len(metric_rows)
    fig, axes = plt.subplots(nr, 3, figsize=(ST.WIDTH, (5.4 if nr == 1 else 4.9 * nr) * ST.CM + 0.25),
                             sharey="row", squeeze=False)
    for i, met in enumerate(metric_rows):
        for j, lv in enumerate([1, 2, 3]):
            ax = axes[i, j]
            _line_panel(ax, summ, enc, lv, met, legend_cats=(i == 0))
            if i == 0:
                ax.set_title(ST.LEVEL_LABEL[lv], fontsize=8.0)
            if j == 0:
                ax.set_ylabel(ST.METRIC_LABEL[met])
            if i == nr - 1:
                ax.set_xlabel("α (bobot pseudo-item)")
    fig.tight_layout(h_pad=0.6, w_pad=0.5)
    has_bl = _baseline(summ, metric_rows[0])[0] is not None
    _model_legend(fig, ksel, has_bl)
    return ST.save(fig, FIG(name))


def _ylim_trunc(ax, vals, pad=0.15):
    lo, hi = np.nanmin(vals), np.nanmax(vals)
    r = (hi - lo) or abs(hi) * 0.05 or 0.01
    ax.set_ylim(lo - pad * r * 3, hi + pad * r * 3)


def fig_ringkasan(summ, enc, alpha, name, ksel):
    mets = ["mae", "p10", "dp_g"]
    fig, axes = plt.subplots(1, 3, figsize=(ST.WIDTH, 5.6 * ST.CM + 0.25))
    w = 0.34
    for ax, met in zip(axes, mets):
        allv = []
        for i, m in enumerate(C.MODELS):
            mu = [float(_get(summ, enc, lv, LEVEL_MEAN, m, met)[0][C.ALPHAS.index(alpha)])
                  for lv in [1, 2, 3]]
            sd = [float(_get(summ, enc, lv, LEVEL_MEAN, m, met)[1][C.ALPHAS.index(alpha)])
                  for lv in [1, 2, 3]]
            x = np.arange(3) + (i - 0.5) * w
            ax.bar(x, mu, width=w * 0.92, color=ST.COLORS[m], alpha=0.85, zorder=2,
                   yerr=sd, error_kw=dict(ecolor="#222222", lw=0.8, capsize=2.2))
            allv += [a - b for a, b in zip(mu, sd)] + [a + b for a, b in zip(mu, sd)]
            d0 = float(_get(summ, enc, 1, LEVEL_MEAN, m, met)[0][0])   # alpha 0 = Default
            ax.axhline(d0, color=ST.COLORS[m], ls=":", lw=1.2, zorder=3)
            allv.append(d0)
        bm, bs = _baseline(summ, met)
        if bm is not None:
            ax.axhline(bm, color=ST.COLORS["BaselineOnly"], ls=(0, (4, 2.5)), lw=1.2, zorder=3)
            allv.append(bm)
        ax.set_xticks(np.arange(3))
        ax.set_xticklabels(["1", "2", "3"])
        ax.set_xlabel("Kombinasi (jumlah atribut input)")
        ax.set_ylabel(ST.METRIC_LABEL[met])
        if met == "mae":
            _ylim_trunc(ax, allv)
        else:
            ax.set_ylim(0, np.nanmax(allv) * 1.12)
        ax.grid(axis="x", visible=False)
        ST.comma_axis(ax)
    fig.tight_layout(w_pad=0.8)
    h = [Patch(facecolor=ST.COLORS[m], alpha=0.85, label=f"{m} (k = {ksel[m]}), α = {alpha}")
         for m in C.MODELS]
    h += [Line2D([0], [0], color=ST.COLORS[m], ls=":", lw=1.2, label=f"Default (α = 0) {m}")
          for m in C.MODELS]
    if _baseline(summ, "p10")[0] is not None or _baseline(summ, "mae")[0] is not None:
        h.append(Line2D([0], [0], color=ST.COLORS["BaselineOnly"], ls=(0, (4, 2.5)), lw=1.2,
                        label=ST.BASELINE_LABEL))
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False,
               title="rata-rata tingkat kombinasi; galat ±1 SD antar fold; sumbu MAE tidak dimulai dari nol",
               title_fontsize=6.6)
    return ST.save(fig, FIG(name))


def fig_warm(per, name, ksel):
    order = ["BaselineOnly"] + C.MODELS
    lab = {"BaselineOnly": "Prediktor baseline", "SVD": f"SVD (k = {ksel['SVD']})",
           "NMF": f"NMF (k = {ksel['NMF']})"}
    fig, axes = plt.subplots(1, 3, figsize=(ST.WIDTH, 5.6 * ST.CM + 0.25),
                             gridspec_kw={"width_ratios": [1, 1.9, 1]})
    def stats_(m, met):
        v = [x for x in per[m][met].values() if x is not None]
        return (np.mean(v), np.std(v, ddof=1)) if len(v) > 1 else (np.nan, np.nan)
    for ax, mets, xl in [(axes[0], ["mae"], ["MAE"]),
                         (axes[1], ["dp_g", "dp_u", "dp_o"], ["Gender", "Usia", "Pekerjaan"]),
                         (axes[2], ["p10"], ["P@10"])]:
        w = 0.26
        allv = []
        for i, m in enumerate(order):
            mu = [stats_(m, met)[0] for met in mets]
            sd = [stats_(m, met)[1] for met in mets]
            x = np.arange(len(mets)) + (i - 1) * w
            ax.bar(x, mu, width=w * 0.92, color=ST.COLORS[m], alpha=0.85, zorder=2, yerr=sd,
                   error_kw=dict(ecolor="#222222", lw=0.8, capsize=2.0))
            allv += list(np.array(mu) - np.array(sd)) + list(np.array(mu) + np.array(sd))
            if any(np.isnan(mu)):
                for xx, v in zip(x, mu):
                    if np.isnan(v):
                        ax.text(xx, 0, "n/a", ha="center", va="bottom", fontsize=6,
                                color=ST.COLORS[m])
        ax.set_xticks(np.arange(len(mets)))
        ax.set_xticklabels(xl)
        ax.grid(axis="x", visible=False)
        if mets == ["mae"]:
            _ylim_trunc(ax, allv)
            ax.set_ylabel("MAE")
        else:
            ax.set_ylim(0, np.nanmax(allv) * 1.12)
            ax.set_ylabel("DP" if len(mets) == 3 else "P@10")
        ST.comma_axis(ax)
    fig.tight_layout(w_pad=0.8)
    h = [Patch(facecolor=ST.COLORS[m], alpha=0.85, label=lab[m]) for m in order]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False,
               title="pengguna lama, α = 0; rata-rata 5 fold, galat ±1 SD; sumbu MAE tidak dimulai dari nol",
               title_fontsize=6.6)
    return ST.save(fig, FIG(name))


# ==========================================================================
# Caption dan pola yang terbaca
# ==========================================================================
F = IO.fnum


def _lvl(summ, enc, lv, m, met, a):
    s = summ[(summ.encoding == enc) & (summ.kombinasi == lv) & (summ.scenario == LEVEL_MEAN) &
             (summ.model == m) & (summ.metric == met) & (summ.alpha == a)]
    return float(s["mean"].iloc[0]) if len(s) else np.nan


def _beats(v, b, met):
    return v < b if LOWER_BETTER[met] else v > b


def pattern_baseline(summ, enc, met, ksel):
    bm, _ = _baseline(summ, met)
    lines = []
    name = ST.METRIC_LABEL[met]
    for m in C.MODELS:
        parts = []
        for lv in [1, 2, 3]:
            vals = {a: _lvl(summ, enc, lv, m, met, a) for a in C.ALPHAS}
            if bm is not None:
                win = [a for a in POS_ALPHAS if _beats(vals[a], bm, met)]
                rel = ("lebih rendah" if LOWER_BETTER[met] else "lebih tinggi")
                wtxt = (f"{rel} dari baseline pada α = {', '.join(map(str, win))}" if win
                        else f"tidak {rel} dari baseline pada α > 0 mana pun")
            else:
                wtxt = "baseline tidak tersedia"
            parts.append(f"{ST.LEVEL_SHORT[lv]} {F(vals[1])} (α = 1) sampai {F(vals[8])} "
                         f"(α = 8), {wtxt}")
        lines.append(f"{m} (k = {ksel[m]}), {name} rata-rata tingkat: " + "; ".join(parts) + ".")
    d0 = {m: _lvl(summ, enc, 1, m, met, 0) for m in C.MODELS}
    btxt = f"; baseline {F(bm)}" if bm is not None else ""
    lines.append(f"Default (α = 0): SVD {F(d0['SVD'])}, NMF {F(d0['NMF'])}{btxt}.")
    return lines


def pattern_dp(summ, enc, ksel):
    lines = []
    for met in ["dp_g", "dp_u", "dp_o"]:
        bm, _ = _baseline(summ, met)
        seg = []
        for m in C.MODELS:
            v0 = _lvl(summ, enc, 1, m, met, 0)
            v8 = [_lvl(summ, enc, lv, m, met, 8) for lv in [1, 2, 3]]
            seg.append(f"{m} dari {F(v0)} (α = 0) menjadi {F(v8[0])}, {F(v8[1])}, {F(v8[2])} "
                       f"pada α = 8 untuk Kombinasi 1, 2, 3")
        bt = f"; baseline {F(bm)}" if bm is not None else "; baseline tidak tersedia"
        lines.append(f"{ST.METRIC_LABEL[met]}: " + "; ".join(seg) + bt + ".")
    return lines


def pattern_ringkasan(summ, enc, alpha, ksel):
    out = []
    for met in ["mae", "p10", "dp_g"]:
        bm, _ = _baseline(summ, met)
        seg = []
        for m in C.MODELS:
            v = [_lvl(summ, enc, lv, m, met, alpha) for lv in [1, 2, 3]]
            seg.append(f"{m} {F(v[0])} / {F(v[1])} / {F(v[2])}")
        bt = f" (baseline {F(bm)})" if bm is not None else ""
        out.append(f"{ST.METRIC_LABEL[met]} pada α = {alpha}, Kombinasi 1 / 2 / 3: " +
                   "; ".join(seg) + bt + ".")
    return out


def pattern_warm(wdf):
    out = []
    g = wdf.set_index(["model", "metric"])
    for met, nm in [("mae", "MAE"), ("p10", "P@10"), ("dp_u", "DP usia")]:
        seg = []
        for m in C.MODELS:
            r = g.loc[(m, met)]
            seg.append(f"{m} {F(r['mean'])}, selisih terhadap baseline {F(r['diff_vs_baseline'], sign=True)} "
                       f"{IO.fci([r['ci95_nb_lo'], r['ci95_nb_hi']])}")
        out.append(f"{nm}: baseline {F(g.loc[('BaselineOnly', met)]['mean'])}; " + "; ".join(seg) + ".")
    return out


def write_captions(summ, wdf, ksel, bl_src):
    k = f"k SVD = {ksel['SVD']}, k NMF = {ksel['NMF']}"
    note0 = ("Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, "
             "pengodean full), karena tanpa pseudo-item seluruh kategori identik.")
    caps = []
    def add(fig, text, pats):
        caps.append(f"## {fig}\n\n**Gambar 4.x** {text}\n\nPola yang terbaca (deskriptif, bukan klaim "
                    "signifikansi):\n\n" + "\n".join(f"- {p}" for p in pats) + "\n")
    for enc, tag in [("full", "pengodean full"), ("member5", "pengodean member5 (lampiran)")]:
        sfx = "full" if enc == "full" else "member5"
        enc_note = note0 if enc == "full" else (note0 + " Pada pengodean member5 titik α = 0 "
                                                "tetap memakai baris Default pengodean full.")
        add(f"K_mae_{sfx}",
            f"MAE pengguna baru terhadap bobot α untuk Kombinasi 1, 2, dan 3 atribut input "
            f"({tag}). Garis biru menunjukkan SVD dan garis oranye menunjukkan NMF; gaya garis dan "
            f"penanda membedakan kategori input. Garis putus-putus abu-abu menunjukkan prediktor "
            f"baseline (μ + b_i) dengan pita ±1 SD. {enc_note} {k}; rata-rata 5 fold, "
            f"pita ±1 SD antar fold.",
            pattern_baseline(summ, enc, "mae", ksel))
        add(f"K_p10_{sfx}",
            f"Presisi Top-10 (ambang popularitas 20 rating) pengguna baru terhadap bobot α untuk "
            f"Kombinasi 1, 2, dan 3 atribut input ({tag}). Prediktor baseline memberikan satu daftar "
            f"Top-10 yang sama untuk seluruh pengguna baru. {enc_note} {k}; rata-rata 5 fold, pita "
            f"±1 SD antar fold.",
            pattern_baseline(summ, enc, "p10", ksel))
        add(f"K_dp_{sfx}",
            f"Demographic Parity (selisih maksimum dan minimum proporsi prediksi ≥ 4,0 antar "
            f"kelompok) pengguna baru untuk gender, usia, dan pekerjaan (baris) pada Kombinasi 1, 2, "
            f"dan 3 atribut input (kolom), {tag}. Nilai lebih kecil berarti proporsi prediksi tinggi "
            f"lebih merata antar kelompok. {enc_note} {k}; rata-rata 5 fold, pita ±1 SD antar fold.",
            pattern_dp(summ, enc, ksel))
        if enc == "full":
            for a in (1, 8):
                add(f"K_ringkasan_alpha{a}_full",
                    f"Ringkasan MAE, P@10, dan DP gender pengguna baru pada α = {a} (pengodean "
                    f"full). Batang menunjukkan rata-rata kategori dalam satu tingkat kombinasi dengan "
                    f"galat ±1 SD antar fold; garis titik-titik berwarna menunjukkan skenario "
                    f"Default (α = 0) setiap model; garis putus-putus abu-abu menunjukkan "
                    f"prediktor baseline. Sumbu MAE tidak dimulai dari nol. {k}.",
                    pattern_ringkasan(summ, enc, a, ksel))
    add("W_warm_vs_baseline_alpha0",
        f"Pengguna lama pada α = 0: MAE, DP (gender, usia, pekerjaan), dan P@10 untuk prediktor "
        f"baseline (μ + b_u + b_i), SVD, dan NMF. Batang menunjukkan rata-rata 5 fold dengan "
        f"galat ±1 SD. Sumbu MAE tidak dimulai dari nol. Selisih terhadap baseline dihitung per "
        f"fold dengan IK 95% Nadeau-Bengio (deskriptif). {k}. Mendukung Tabel 4.2 dan Tabel 4.6.",
        pattern_warm(wdf))
    head = ("# Draf caption gambar recall Bab 4\n\nSumber baseline: " + bl_src + ". Seluruh angka "
            "berasal dari `tables/kombinasi_summary.csv` dan `tables/warm_vs_baseline_alpha0.csv`. "
            "Butir pola hanya mendeskripsikan angka; perbandingan dengan baseline tidak termasuk "
            "keluarga uji Bab 3.\n")
    (IO.DIRS["W4"] / "captions.md").write_text(head + "\n" + "\n".join(caps), encoding="utf-8")


# ==========================================================================
def run() -> dict:
    IO.log("== W4 kombinasi 1/2/3 vs baseline")
    ksel = IO.k_selected()
    df, bl_src = build_long()
    if "DP dan P@10 tidak tersedia" in bl_src:
        IO.issue("W4", "W3 tidak tersedia atau gagal: baseline hanya MAE (dari cache); DP dan P@10 "
                       "baseline ditandai tidak tersedia")
    summ = summarize(df)
    vsb = vs_baseline(df)
    IO.write_csv(df, TAB("kombinasi_long.csv"))
    IO.write_csv(summ, TAB("kombinasi_summary.csv"))
    IO.write_csv(vsb, TAB("kombinasi_vs_baseline.csv"))
    wdf, per, _ = warm_alpha0()
    IO.write_csv(wdf, TAB("warm_vs_baseline_alpha0.csv"))
    figs = []
    with plt.rc_context():   # gaya recall tidak bocor ke grafik notebook sesudahnya
        ST.setup()
        for enc, sfx in [("full", "full"), ("member5", "member5")]:
            figs += fig_lines(summ, enc, ["mae"], f"K_mae_{sfx}", ksel)
            figs += fig_lines(summ, enc, ["p10"], f"K_p10_{sfx}", ksel)
            figs += fig_lines(summ, enc, ["dp_g", "dp_u", "dp_o"], f"K_dp_{sfx}", ksel)
        figs += fig_ringkasan(summ, "full", 1, "K_ringkasan_alpha1_full", ksel)
        figs += fig_ringkasan(summ, "full", 8, "K_ringkasan_alpha8_full", ksel)
        figs += fig_warm(per, "W_warm_vs_baseline_alpha0", ksel)
    write_captions(summ, wdf, ksel, bl_src)
    IO.log(f"  W4: {len(figs)} berkas gambar, baseline = {bl_src}")
    return {"n_figures": len(figs), "baseline_source": bl_src, "summary": summ, "warm": wdf}


def key_patterns(summ: pd.DataFrame, ksel: dict) -> list:
    """Tiga pola utama (deskriptif) untuk ringkasan terminal."""
    out = []
    bm, _ = _baseline(summ, "mae")
    if bm is not None:
        seg = []
        for m in C.MODELS:
            win = sorted({a for lv in [1, 2, 3] for a in POS_ALPHAS
                          if _lvl(summ, "full", lv, m, "mae", a) < bm})
            seg.append(f"{m}: " + (f"MAE < baseline pada α {win} (salah satu tingkat)" if win
                                   else "MAE tidak pernah di bawah baseline pada α > 0"))
        out.append(f"MAE full vs baseline ({F(bm)}): " + "; ".join(seg))
    bp, _ = _baseline(summ, "p10")
    seg = []
    for m in C.MODELS:
        v = {lv: _lvl(summ, "full", lv, m, "p10", 8) for lv in [1, 2, 3]}
        seg.append(f"{m} α=8 K1/K2/K3 = {F(v[1])}/{F(v[2])}/{F(v[3])}")
    out.append("P@10 full: " + "; ".join(seg) + (f" (baseline {F(bp)})" if bp is not None else ""))
    bd, _ = _baseline(summ, "dp_g")
    seg = []
    for m in C.MODELS:
        v0 = _lvl(summ, "full", 1, m, "dp_g", 0)
        v8 = _lvl(summ, "full", 3, m, "dp_g", 8)
        seg.append(f"{m} {F(v0)} (α=0) ke {F(v8)} (K3, α=8)")
    out.append("DP gender full: " + "; ".join(seg) + (f" (baseline {F(bd)})" if bd is not None else ""))
    return out
