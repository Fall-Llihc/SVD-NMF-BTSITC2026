"""
style.py
========
Gaya matplotlib recall Bab 4. Memakai ulang plots_skripsi.setup_matplotlib_style lalu
menyesuaikan: tanpa judul di dalam gambar, lebar 16 cm, PNG 300 dpi + PDF vektor, desimal koma
(FuncFormatter), label Indonesia. plots_skripsi tidak memiliki warna model, sehingga dipakai
biru #1f6fb2 (SVD), oranye #b8661a (NMF), abu-abu #6b6b6b (BaselineOnly).
"""
from __future__ import annotations

import math

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from src import plots_skripsi as PS

CM = 1 / 2.54
WIDTH = 16 * CM
COLORS = {"SVD": "#1f6fb2", "NMF": "#b8661a", "BaselineOnly": "#6b6b6b"}
MODEL_DX = {"SVD": -0.06, "NMF": 0.06}
# kategori dalam satu panel dibedakan dengan gaya garis dan penanda
CAT_STYLE = {
    "gender": ("-", "o"), "age": ("--", "s"), "occ": (":", "^"),
    "gender_age": ("-", "o"), "gender_occ": ("--", "s"), "age_occ": (":", "^"),
    "gender_age_occ": ("-", "o"),
}
CAT_LABEL = {"gender": "Gender", "age": "Usia", "occ": "Pekerjaan", "gender_age": "Gender + Usia",
             "gender_occ": "Gender + Pekerjaan", "age_occ": "Usia + Pekerjaan",
             "gender_age_occ": "Gender + Usia + Pekerjaan", "default": "Default (α = 0)"}
LEVEL_LABEL = {1: "Kombinasi 1 (satu atribut)", 2: "Kombinasi 2 (dua atribut)",
               3: "Kombinasi 3 (tiga atribut)"}
LEVEL_SHORT = {1: "Kombinasi 1", 2: "Kombinasi 2", 3: "Kombinasi 3"}
METRIC_LABEL = {"mae": "MAE", "p10": "P@10", "p10_nothr": "P@10 (tanpa ambang)",
                "dp_g": "DP gender", "dp_u": "DP usia", "dp_o": "DP pekerjaan"}
BASELINE_LABEL = "Prediktor baseline (BaselineOnly)"
NOTE = "k SVD = 20, k NMF = 200; rata-rata 5 fold, pita/galat ±1 SD"


def setup() -> None:
    PS.setup_matplotlib_style()
    plt.rcParams.update({"font.size": 8.0, "axes.labelsize": 8.2, "xtick.labelsize": 7.6,
                         "ytick.labelsize": 7.6, "legend.fontsize": 7.2, "axes.titlesize": 8.4,
                         "axes.titleweight": "bold", "pdf.fonttype": 42, "svg.hashsalt": "bab4",
                         "path.simplify": False})


def _fmt(v, locs):
    locs = sorted(set(round(x, 12) for x in locs))
    step = min((b - a for a, b in zip(locs, locs[1:])), default=abs(v) or 1)
    nd = max(0, min(6, -int(math.floor(math.log10(step))) if step > 0 else 2))
    s = f"{v:.{nd}f}"
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace("-", "−").replace(".", ",")


def comma_axis(ax, which: str = "y") -> None:
    axis = ax.yaxis if which == "y" else ax.xaxis
    axis.set_major_formatter(FuncFormatter(lambda v, p, a=axis: _fmt(v, a.get_majorticklocs())))


def save(fig, base_path) -> list:
    out = []
    for ext in ("png", "pdf"):
        p = base_path.with_suffix(f".{ext}")
        kw = {"metadata": {"CreationDate": None, "ModDate": None, "Producer": None,
                           "Creator": None}} if ext == "pdf" else {"metadata": {"Software": None}}
        fig.savefig(p, dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white", **kw)
        out.append(p)
    plt.close(fig)
    return out
