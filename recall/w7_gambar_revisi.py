"""
w7_gambar_revisi.py
===================
W7: gambar Bab 4 versi revisi pasca-bimbingan pra-sidang (11 Des 2026). Tidak ada pelatihan.

Konsep (menggantikan Gambar 4.2, 4.4, 4.5, 4.6 dan Lampiran B lama):
- Jalur pengguna baru, pengodean kontras (full), k terpilih (SVD 20, NMF 200).
- Baris = model (SVD, NMF); kolom = atribut tunggal (gender, usia, pekerjaan) dan atribut
  gabungan (gender + usia, gender + pekerjaan, usia + pekerjaan, lengkap).
- Garis hitam putus-putus = profil Default pada alpha yang SAMA (pembanding F3b), karena
  Default ikut berubah seiring alpha.
- Garis abu-abu titik-strip + pita = prediktor baseline (BaselineOnly), rata-rata per fold
  dari W3 (bukan estimasi gabungan), +/- 1 SD.
- Setiap kategori: rata-rata 5 fold dengan pita +/- 1 SD. Sumbu y sama untuk keempat panel.
- Tanpa judul di dalam gambar; label Indonesia; desimal koma.

Berkas (outputs/bab4_recall/07_gambar_revisi/):
  R_mae_full, R_p10_full, R_dp_gender_full, R_dp_usia_full, R_dp_pekerjaan_full (pengguna baru)
  R_warm_encoding (pengguna lama: MAE, kesenjangan gender, amplifikasi genre per skema)

Jalankan dari folder OpsiC-v3: python -m recall.w7_gambar_revisi
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from recall import io_utils as IO  # noqa: E402
from recall import style as ST  # noqa: E402
from src import config as C  # noqa: E402

OUT_DIR_TANPA_BASELINE = IO.OUT / "09_gambar_tanpa_baseline"
OUT_DIR = IO.OUT / "07_gambar_revisi"
ALPHAS = [0, 1, 2, 4, 8]
SINGLE = ["gender", "age", "occ"]
COMBO = ["gender_age", "gender_occ", "age_occ", "gender_age_occ"]
CAT_COLOR = {"gender": "#0072B2", "age": "#D55E00", "occ": "#009E73",
             "gender_age": "#CC79A7", "gender_occ": "#56B4E9", "age_occ": "#E69F00",
             "gender_age_occ": "#A51C30"}
CAT_MARK = {"gender": "s", "age": "^", "occ": "D", "gender_age": "v", "gender_occ": "P",
            "age_occ": "X", "gender_age_occ": "*"}
CAT_LABEL = {"gender": "Gender", "age": "Usia", "occ": "Pekerjaan",
             "gender_age": "Gender + Usia", "gender_occ": "Gender + Pekerjaan",
             "age_occ": "Usia + Pekerjaan", "gender_age_occ": "Gender + Usia + Pekerjaan"}
DEFAULT_LABEL = "Default (tanpa atribut), α sama"
BASE_LABEL = "Prediktor baseline (BaselineOnly) ±1 SD"
MODEL_LABEL = {"SVD": "SVD (k = 20)", "NMF": "NMF (k = 200)"}
COLS = {"single": "Atribut tunggal", "combo": "Atribut gabungan"}
METRICS = {
    "mae": ("MAE", "R_mae_full"),
    "p10": ("P@10", "R_p10_full"),
    "dp_g": ("ΔDP gender", "R_dp_gender_full"),
    "dp_u": ("ΔDP usia", "R_dp_usia_full"),
    "dp_o": ("ΔDP pekerjaan", "R_dp_pekerjaan_full"),
}
ENC_STYLE = {"full": ("#b8661a", "s", "-", "Kontras (full)"),
             "member5": ("#1f6fb2", "o", "--", "Member-only (member5)"),
             "membermean": ("#2a9d5c", "^", ":", "Member-only (membermean)")}


def _baseline(path: str) -> pd.DataFrame:
    p = IO.DIRS["W3"] / "baseline_full_summary.csv"
    df = pd.read_csv(p)
    return df[df.path == path].set_index("metric")


def _cold_series(d, model, k, scen, metric):
    """Rata-rata dan SD 5 fold per alpha. alpha = 0 memakai Default (tanpa pseudo-item)."""
    mean, sd = [], []
    for a in ALPHAS:
        if a == 0:
            s = d[(d.path == "cold") & (d.model == model) & (d.k == k) & (d.alpha == 0) &
                  (d.scenario == "default") & (d.encoding == "full") & (d.variant == "-")]
        else:
            s = d[(d.path == "cold") & (d.model == model) & (d.k == k) & (d.alpha == a) &
                  (d.scenario == scen) & (d.encoding == "full") & (d.variant == "-")]
        v = s[metric].to_numpy(float)
        if v.size != len(C.SEEDS):
            IO.issue("W7", f"{model} {scen} a={a} {metric}: {v.size} fold")
        mean.append(v.mean())
        sd.append(v.std(ddof=1))
    return np.array(mean), np.array(sd)


def figure_cold(d, ksel, metric, ylabel, fname, bl, out_dir=None) -> list:
    out_dir = out_dir or OUT_DIR
    fig, axes = plt.subplots(2, 2, figsize=(ST.WIDTH, ST.WIDTH * 0.78), sharex=True,
                             sharey=True)
    x = np.arange(len(ALPHAS))
    for r, model in enumerate(C.MODELS):
        k = ksel[model]
        dm, dsd = _cold_series(d, model, k, "default", metric)
        for c, cats in enumerate([SINGLE, COMBO]):
            ax = axes[r, c]
            if bl is not None:
                b_m, b_sd = bl.loc[metric, "mean"], bl.loc[metric, "sd"]
                ax.axhspan(b_m - b_sd, b_m + b_sd, color="#9a9a9a", alpha=0.18, lw=0, zorder=0)
                ax.axhline(b_m, color="#6b6b6b", ls="-.", lw=1.1, zorder=1)
            for cat in cats:
                m, sd = _cold_series(d, model, k, cat, metric)
                col = CAT_COLOR[cat]
                ax.fill_between(x, m - sd, m + sd, color=col, alpha=0.12, lw=0, zorder=2)
                ax.plot(x, m, color=col, marker=CAT_MARK[cat], ms=4.2, lw=1.4, zorder=3)
            ax.plot(x, dm, color="black", ls="--", marker="o", ms=3.6, lw=1.4, zorder=4)
            ax.set_xticks(x, [str(a) for a in ALPHAS])
            if r == 0:
                ax.set_title(COLS["single" if c == 0 else "combo"])
            if c == 0:
                ax.set_ylabel(f"{MODEL_LABEL[model]}\n{ylabel}")
            if r == 1:
                ax.set_xlabel("α (bobot pseudo-item)")
            ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
            ST.comma_axis(ax, "y")
    handles = [Line2D([], [], color="black", ls="--", marker="o", ms=3.6, label=DEFAULT_LABEL)]
    handles += [Line2D([], [], color=CAT_COLOR[c], marker=CAT_MARK[c], ms=4.2, lw=1.4,
                       label=CAT_LABEL[c]) for c in SINGLE + COMBO]
    if bl is not None:
        handles.append(Line2D([], [], color="#6b6b6b", ls="-.", lw=1.1, label=BASE_LABEL))
    handles.append(Patch(facecolor="#bdbdbd", alpha=0.5, label="Pita ±1 SD antar fold"))
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.17, 1, 1))
    return ST.save(fig, out_dir / fname)


def figure_warm_encoding(d, ksel, bl, out_dir=None) -> list:
    out_dir = out_dir or OUT_DIR
    panels = [("mae", "MAE", True), ("gap_gender", "Kesenjangan gender (ΔG)", True),
              ("amp_gender", "Amplifikasi genre A(α)", False)]
    fig, axes = plt.subplots(2, 3, figsize=(ST.WIDTH, ST.WIDTH * 0.62), sharex=True)
    x = np.arange(len(ALPHAS))
    for r, model in enumerate(C.MODELS):
        k = ksel[model]
        for c, (met, lab, has_bl) in enumerate(panels):
            ax = axes[r, c]
            if has_bl and bl is not None:
                b_m = bl.loc[met, "mean"]
                ax.axhline(b_m, color="#6b6b6b", ls="-.", lw=1.1)
            for j, (enc, (col, mk, ls, _)) in enumerate(ENC_STYLE.items()):
                means, sds = [], []
                for a in ALPHAS:
                    e = "full" if a == 0 else enc
                    s = d[(d.path == "warm") & (d.model == model) & (d.k == k) &
                          (d.alpha == a) & (d.encoding == e) & (d.variant == "-")][met]
                    v = s.to_numpy(float)
                    means.append(v.mean())
                    sds.append(v.std(ddof=1))
                xo = x + (j - 1) * 0.08
                ax.errorbar(xo, means, yerr=sds, color=col, marker=mk, ms=3.6, ls=ls, lw=1.3,
                            capsize=2, elinewidth=0.8)
            if met == "amp_gender":
                ax.axhline(0, color="black", lw=0.6)
            ax.set_xticks(x, [str(a) for a in ALPHAS])
            if r == 0:
                ax.set_title(lab)
            if c == 0:
                ax.set_ylabel(MODEL_LABEL[model])
            if r == 1:
                ax.set_xlabel("α (bobot pseudo-item)")
            ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
            ST.comma_axis(ax, "y")
    handles = [Line2D([], [], color=col, marker=mk, ls=ls, lw=1.3, label=lab)
               for col, mk, ls, lab in ENC_STYLE.values()]
    if bl is not None:
        handles.append(Line2D([], [], color="#6b6b6b", ls="-.", lw=1.1,
                              label="Prediktor baseline (BaselineOnly)"))
    fig.legend(handles=handles, loc="lower center", ncol=2 if bl is not None else 3,
               frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.11 if bl is not None else 0.07, 1, 1))
    return ST.save(fig, out_dir / "R_warm_encoding")


def run(tanpa_baseline: bool = False) -> list:
    """tanpa_baseline=True: versi buku setelah revisi dosen 14 Des 2026 (prediktor baseline
    tidak dipakai sebagai pembanding). Keluaran ke 09_gambar_tanpa_baseline/."""
    IO.log("== W7 gambar revisi" + (" (tanpa baseline)" if tanpa_baseline else ""))
    ST.setup()
    out_dir = OUT_DIR_TANPA_BASELINE if tanpa_baseline else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    d = IO.table()
    ksel = IO.k_selected()
    if tanpa_baseline:
        bl_cold = bl_warm = None
    else:
        bl_cold, bl_warm = _baseline("cold"), _baseline("warm")
    files = []
    for met, (ylab, fname) in METRICS.items():
        files += figure_cold(d, ksel, met, ylab, fname, bl_cold, out_dir)
    files += figure_warm_encoding(d, ksel, bl_warm, out_dir)
    IO.log(f"  W7: {len(files)} berkas gambar")
    return files


if __name__ == "__main__":
    import sys
    run(tanpa_baseline="--tanpa-baseline" in sys.argv)
