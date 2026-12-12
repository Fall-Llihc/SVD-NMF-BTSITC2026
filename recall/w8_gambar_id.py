"""
w8_gambar_id.py
===============
W8: versi berlabel Indonesia untuk dua gambar Bab 4 yang belum ada di W7 (12 Des 2026).
Tidak ada pelatihan; angka dibaca dari JSON utama.

- R_disparitas_alpha_full (Gambar 4.1 buku): kesenjangan ΔG, ΔA, ΔO terhadap α pada pengodean
  kontras (full), k terpilih (SVD 20, NMF 200). Kolom kiri pengguna lama, kanan pengguna baru
  (α = 0 profil Default, α > 0 profil lengkap gender + usia + pekerjaan). Rata-rata ± 1 SD
  lima fold. Sama dengan outputs/figures/03_disparitas_alpha.png, hanya label dan format.
- R_pareto_full (Gambar 4.8 buku): front Pareto MAE terhadap ΔG, ΔA, ΔO, 25 konfigurasi
  k × α per model, dibaca langsung dari analysis.pareto (sama dengan 04_pareto.png).
  Penanda besar = anggota front; garis putus-putus menghubungkan anggota front.

Jalankan dari folder OpsiC-v3: python -m recall.w8_gambar_id
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

from recall import io_utils as IO  # noqa: E402
from recall import style as ST  # noqa: E402
from src import config as C  # noqa: E402

OUT_DIR = IO.OUT / "08_gambar_id"
ALPHAS = [0, 1, 2, 4, 8]
METS = [("gap_gender", "ΔG"), ("gap_age_ref", "ΔA"), ("gap_occ", "ΔO")]
PATHS = [("warm", "Pengguna lama"), ("cold", "Pengguna baru")]
MODEL_LABEL = {"SVD": "SVD (k = 20)", "NMF": "NMF (k = 200)"}


def _nice(ax, which="y"):
    axis = ax.yaxis if which == "y" else ax.xaxis
    axis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
    ST.comma_axis(ax, which)


def _series(d, path, model, k, met):
    mean, sd = [], []
    for a in ALPHAS:
        s = d[(d.path == path) & (d.model == model) & (d.k == k) & (d.alpha == a) &
              (d.encoding == "full") & (d.variant == "-")]
        if path == "cold":
            s = s[s.scenario == ("default" if a == 0 else C.COLD_PRIMARY_SCENARIO)]
        v = s[met].to_numpy(float)
        if v.size != len(C.SEEDS):
            IO.issue("W8", f"{path} {model} a={a} {met}: {v.size} fold")
        mean.append(v.mean())
        sd.append(v.std(ddof=1))
    return np.array(mean), np.array(sd)


def figure_disparitas(d, ksel) -> list:
    fig, axes = plt.subplots(3, 2, figsize=(ST.WIDTH, ST.WIDTH * 1.05), sharex=True)
    x = np.arange(len(ALPHAS))
    for j, (path, plab) in enumerate(PATHS):
        for i, (met, mlab) in enumerate(METS):
            ax = axes[i, j]
            for model in C.MODELS:
                m, sd = _series(d, path, model, ksel[model], met)
                ax.errorbar(x + ST.MODEL_DX[model], m, yerr=sd, color=ST.COLORS[model],
                            marker="o" if model == "SVD" else "s", ms=3.8, lw=1.3, capsize=2,
                            elinewidth=0.8)
            ax.set_xticks(x, [str(a) for a in ALPHAS])
            if i == 0:
                ax.set_title(plab)
            if j == 0:
                ax.set_ylabel(f"Kesenjangan {mlab}")
            if i == 2:
                ax.set_xlabel("α (bobot pseudo-item)")
            _nice(ax, "y")
    handles = [Line2D([], [], color=ST.COLORS[m], marker="o" if m == "SVD" else "s", ms=3.8,
                      lw=1.3, label=MODEL_LABEL[m]) for m in C.MODELS]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return ST.save(fig, OUT_DIR / "R_disparitas_alpha_full")


def figure_pareto(P) -> list:
    axn = [("MAE_vs_gap_gender", "ΔG"), ("MAE_vs_gap_age_ref", "ΔA"),
           ("MAE_vs_gap_occ", "ΔO")]
    fig, axes = plt.subplots(3, 2, figsize=(ST.WIDTH, ST.WIDTH * 1.15))
    counts = {}
    for j, (path, plab) in enumerate(PATHS):
        for i, (name, mlab) in enumerate(axn):
            ax = axes[i, j]
            v = P[path][name]
            pts = v["points"]
            for p in sorted(pts, key=lambda q: q["on_front"]):
                col = ST.COLORS[p["model"]]
                on = p["on_front"]
                ax.errorbar(p["mae"], p["disp"], xerr=p["mae_sd"], yerr=p["disp_sd"],
                            fmt="o" if p["model"] == "SVD" else "s", color=col,
                            ms=4.6 if on else 2.6, alpha=1.0 if on else 0.35,
                            mec="black" if on else col, mew=0.6 if on else 0,
                            elinewidth=0.6, capsize=1.2, zorder=3 if on else 2)
            fr = sorted(v["front"], key=lambda q: q["mae"])
            ax.plot([p["mae"] for p in fr], [p["disp"] for p in fr], color="black", ls="--",
                    lw=0.8, zorder=1)
            counts[(path, mlab)] = (sum(p["model"] == "SVD" for p in fr),
                                    sum(p["model"] == "NMF" for p in fr))
            if i == 0:
                ax.set_title(plab)
            if j == 0:
                ax.set_ylabel(f"Kesenjangan {mlab}")
            if i == 2:
                ax.set_xlabel("MAE (rata-rata lima fold)")
            _nice(ax, "y")
            _nice(ax, "x")
    handles = [Line2D([], [], color=ST.COLORS["SVD"], marker="o", ls="", ms=4.6, mec="black",
                      mew=0.6, label="SVD, anggota front"),
               Line2D([], [], color=ST.COLORS["NMF"], marker="s", ls="", ms=4.6, mec="black",
                      mew=0.6, label="NMF, anggota front"),
               Line2D([], [], color=ST.COLORS["SVD"], marker="o", ls="", ms=2.6, alpha=0.4,
                      label="SVD, didominasi"),
               Line2D([], [], color=ST.COLORS["NMF"], marker="s", ls="", ms=2.6, alpha=0.4,
                      label="NMF, didominasi"),
               Line2D([], [], color="black", ls="--", lw=0.8, label="Front Pareto")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    IO.log(f"  W8 anggota front (SVD, NMF): {counts}")
    return ST.save(fig, OUT_DIR / "R_pareto_full")


def run() -> list:
    IO.log("== W8 gambar berlabel Indonesia")
    ST.setup()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d = IO.table()
    ksel = IO.k_selected()
    files = figure_disparitas(d, ksel)
    files += figure_pareto(IO.analysis()["pareto"])
    IO.log(f"  W8: {len(files)} berkas gambar")
    return files


if __name__ == "__main__":
    run()
