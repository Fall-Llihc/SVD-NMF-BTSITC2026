"""
Generator Plot & Tabel Analisis Versi Skripsi — Opsi C v3
=========================================================
Membaca hasil agregasi 5-fold langsung dari `outputs/hasil_running_opsiC_v3.json`
(tanpa training ulang dan tanpa perlu membaca ulang cache PKL).

Output gambar (PNG 300 DPI, anti-overlap):
    outputs/figures/skripsi_v3/
Output tabel (CSV & Markdown ringkasan + caption):
    outputs/tables_skripsi/
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D


# =============================================================================
# 1. KONFIGURASI PATH (DISESUAIKAN UNTUK LAPTOP LOKAL)
# =============================================================================
DEFAULT_PROJECT_ROOT = Path(
    r"C:\Users\falih\Documents\Personal Documents\Telkom University\TA\Running\PCLAB\OpsiC-v3"
)
DEFAULT_DATA_DIR = DEFAULT_PROJECT_ROOT / "data" / "ml-1m"
DEFAULT_SRC_DIR = DEFAULT_PROJECT_ROOT / "src"


def resolve_project_root(custom_root: Optional[Path] = None) -> Path:
    """Menentukan root proyek dengan prioritas path lokal yang diminta."""
    if custom_root is not None:
        return Path(custom_root)
    if DEFAULT_PROJECT_ROOT.exists():
        return DEFAULT_PROJECT_ROOT
    # Fallback jika skrip dijalankan dari dalam folder src/
    candidate = Path(__file__).resolve().parent.parent
    if (candidate / "outputs").exists():
        return candidate
    return Path.cwd()


# =============================================================================
# 2. KONSTANTA DESAIN, PALET WARNA (COLORBLIND-FRIENDLY), DAN LABEL
# =============================================================================
ALPHAS = [0, 1, 2, 4, 8]
ALPHA_LABELS = ["0", "1", "2", "4", "8"]
X_POS = np.arange(len(ALPHAS), dtype=float)

SINGLE_SCENARIOS = ["default", "gender", "age", "occ"]
COMBO_SCENARIOS = ["default", "gender_age", "gender_occ", "age_occ", "gender_age_occ"]
NON_DEFAULT_SCENARIOS = [
    "gender",
    "age",
    "occ",
    "gender_age",
    "gender_occ",
    "age_occ",
    "gender_age_occ",
]
ALL_SCENARIOS = ["default"] + NON_DEFAULT_SCENARIOS

SCENARIO_LABELS = {
    "default": "Default (Baseline)",
    "gender": "Gender",
    "age": "Usia",
    "occ": "Pekerjaan",
    "gender_age": "Gender + Usia",
    "gender_occ": "Gender + Pekerjaan",
    "age_occ": "Usia + Pekerjaan",
    "gender_age_occ": "Gender + Usia + Pekerjaan",
}

SCENARIO_SHORT = {
    "default": "Default",
    "gender": "Gender",
    "age": "Usia",
    "occ": "Pekerjaan",
    "gender_age": "Gender+Usia",
    "gender_occ": "Gender+Pek.",
    "age_occ": "Usia+Pek.",
    "gender_age_occ": "Lengkap (G+U+P)",
}

# Palet Okabe-Ito / Tol + pembeda marker & linestyle (aman dicetak hitam-putih)
SCENARIO_STYLE = {
    "default":        {"color": "#111111", "ls": "--", "marker": "o", "lw": 2.3, "ms": 6.0, "z": 5},
    "gender":         {"color": "#0072B2", "ls": "-",  "marker": "s", "lw": 1.9, "ms": 5.5, "z": 3},
    "age":            {"color": "#D55E00", "ls": "-",  "marker": "^", "lw": 1.9, "ms": 6.0, "z": 3},
    "occ":            {"color": "#009E73", "ls": "-",  "marker": "D", "lw": 1.9, "ms": 5.2, "z": 3},
    "gender_age":     {"color": "#CC79A7", "ls": "-",  "marker": "v", "lw": 1.9, "ms": 5.8, "z": 3},
    "gender_occ":     {"color": "#56B4E9", "ls": "-.", "marker": "P", "lw": 1.9, "ms": 6.0, "z": 3},
    "age_occ":        {"color": "#E69F00", "ls": ":",  "marker": "X", "lw": 2.1, "ms": 6.0, "z": 3},
    "gender_age_occ": {"color": "#B2182B", "ls": "-",  "marker": "*", "lw": 2.4, "ms": 8.2, "z": 6},
}

ENCODING_LABELS = {
    "full": "Full / Contrast (5 vs 1)",
    "member5": "Member-only (member5)",
    "membermean": "Member-only (membermean)",
}

ENCODING_STYLE = {
    "full":       {"color": "#D55E00", "ls": "-",  "marker": "s", "lw": 2.2, "ms": 6.0, "dx": -0.08},
    "member5":    {"color": "#0072B2", "ls": "--", "marker": "o", "lw": 2.2, "ms": 6.0, "dx": 0.00},
    "membermean": {"color": "#009E73", "ls": ":",  "marker": "^", "lw": 2.2, "ms": 6.2, "dx": 0.08},
}

AGE_ORDER = ["Under 18", "18-24", "25-34", "35-44", "45-49", "50-55", "56+"]
OCC_ORDER = [
    "Keahlian tinggi",
    "Keahlian menengah",
    "Pelajar/mahasiswa",
    "Tidak bekerja",
    "Tidak terklasifikasi",
]


def setup_matplotlib_style() -> None:
    """Atur gaya Matplotlib yang bersih, akademik, dan bebas teks bertumpuk."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "font.size": 9.8,
            "axes.titlesize": 11.0,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.0,
            "xtick.labelsize": 9.2,
            "ytick.labelsize": 9.2,
            "legend.fontsize": 8.8,
            "figure.titlesize": 13.0,
            "figure.titleweight": "bold",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.28,
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "savefig.dpi": 300,
        }
    )


# =============================================================================
# 3. PEMUATAN & PERSIAPAN DATA DARI JSON
# =============================================================================
def load_experiment_json(json_path: Path) -> dict:
    if not json_path.exists():
        raise FileNotFoundError(
            f"File JSON hasil tidak ditemukan di:\n  {json_path}\n"
            "Pastikan path proyek lokal sudah benar."
        )
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def prepare_dataframe(data: dict) -> Tuple[pd.DataFrame, Dict[str, int], Dict[str, Dict[str, float]]]:
    """Memuat analysis.table, k terpilih, dan referensi BaselineOnly secara defensif."""
    analysis = data["analysis"]
    k_selected = {
        str(m): int(k) for m, k in analysis.get("k_selected", {"SVD": 20, "NMF": 200}).items()
    }

    df = pd.DataFrame(analysis["table"])

    # Buang sel divergen jika ada
    if "diverged" in df.columns:
        df = df[df["diverged"] != True].copy()  # noqa: E712

    # Gabungkan kolom amplifikasi genre warm (amp_gender) & cold (amp_gender_descriptive)
    if "amp_gender" in df.columns and "amp_gender_descriptive" in df.columns:
        df["amp_gender_unified"] = df["amp_gender"].combine_first(df["amp_gender_descriptive"])
    elif "amp_gender_descriptive" in df.columns:
        df["amp_gender_unified"] = df["amp_gender_descriptive"]
    elif "amp_gender" in df.columns:
        df["amp_gender_unified"] = df["amp_gender"]
    else:
        df["amp_gender_unified"] = np.nan

    # Normalisasi variant
    if "variant" in df.columns:
        df["variant"] = df["variant"].fillna("-").astype(str)
    else:
        df["variant"] = "-"

    # Ekstrak referensi BaselineOnly (bias-only) untuk jalur cold dan warm
    baselines = extract_baseline_metrics(data, df)
    return df, k_selected, baselines


def extract_baseline_metrics(data: dict, df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Mencari metrik BaselineOnly (bias-only) dari table atau struktur analysis JSON."""
    out: Dict[str, Dict[str, float]] = {"cold": {}, "warm": {}}
    metrics = ["mae", "gap_gender", "gap_age_ref", "gap_occ", "p10"]

    # 1. Cek langsung di analysis.table
    mask_bl = df["model"].astype(str).str.lower().str.contains("baseline")
    if mask_bl.any():
        bl_df = df[mask_bl]
        for path in ["cold", "warm"]:
            sub = bl_df[bl_df["path"] == path]
            if not sub.empty:
                for m in metrics:
                    if m in sub.columns and sub[m].notna().any():
                        out[path][m] = float(sub[m].mean())

    # 2. Cek kunci lain di analysis (mis. baseline / baseline_only / h1)
    analysis = data.get("analysis", {})
    for key in ["baseline", "baselines", "baseline_only"]:
        block = analysis.get(key)
        if isinstance(block, dict):
            for path in ["cold", "warm"]:
                pblock = block.get(path)
                if isinstance(pblock, dict):
                    for m in metrics:
                        if m not in out[path] and m in pblock:
                            val = pblock[m]
                            if isinstance(val, dict) and "mean" in val:
                                out[path][m] = float(val["mean"])
                            elif isinstance(val, (int, float)):
                                out[path][m] = float(val)

    # 3. Fallback nilai BaselineOnly yang dilaporkan pada protokol Opsi C v3.4 jika tidak tersimpan di table
    #    (hanya dipakai bila tidak ditemukan otomatis di JSON)
    fallback_paper = {
        "cold": {"mae": 0.7804, "gap_gender": 0.0187},
        "warm": {"mae": 0.7193, "gap_gender": 0.0283, "gap_age_ref": 0.0954, "gap_occ": 0.0487},
    }
    for path in ["cold", "warm"]:
        for m, val in fallback_paper[path].items():
            if m not in out[path]:
                out[path][m] = val
    return out


def get_cold_series(
    df: pd.DataFrame,
    model: str,
    k_val: int,
    encoding: str,
    scenario: str,
    metric: str,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Mengambil rata-rata & SD (5-fold) sepanjang alpha = [0, 1, 2, 4, 8]
    untuk jalur cold-start. Titik alpha = 0 secara otomatis mengacu ke
    (encoding='full', scenario='default', alpha=0) jika belum diduplikasi.
    """
    base = df[(df["path"] == "cold") & (df["model"] == model) & (df["k"] == k_val) & (df["variant"] == "-")]
    means, stds = [], []

    for a in ALPHAS:
        if a == 0:
            sub = base[(base["encoding"] == encoding) & (base["scenario"] == scenario) & (base["alpha"] == 0)]
            if sub.empty:
                sub = base[(base["encoding"] == encoding) & (base["scenario"] == "default") & (base["alpha"] == 0)]
            if sub.empty:
                sub = base[(base["encoding"] == "full") & (base["scenario"] == "default") & (base["alpha"] == 0)]
        else:
            sub = base[(base["encoding"] == encoding) & (base["scenario"] == scenario) & (base["alpha"] == a)]

        vals = sub[metric].dropna().to_numpy(dtype=float) if metric in sub.columns else np.array([])
        if len(vals) > 0:
            means.append(float(np.mean(vals)))
            stds.append(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0)
        else:
            means.append(np.nan)
            stds.append(np.nan)

    return np.array(means, dtype=float), np.array(stds, dtype=float)


def get_cold_delta_series(
    df: pd.DataFrame,
    model: str,
    k_val: int,
    encoding: str,
    scenario: str,
    metric: str,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Menghitung selisih berpasangan lintas fold:
        Delta(alpha) = Metrik(scenario, alpha, fold) - Metrik(default, alpha, fold)
    """
    base = df[(df["path"] == "cold") & (df["model"] == model) & (df["k"] == k_val) & (df["variant"] == "-")]
    means, stds = [], []

    for a in ALPHAS:
        if a == 0 or scenario == "default":
            means.append(0.0)
            stds.append(0.0)
            continue

        sub_s = base[(base["encoding"] == encoding) & (base["scenario"] == scenario) & (base["alpha"] == a)]
        sub_d = base[(base["encoding"] == encoding) & (base["scenario"] == "default") & (base["alpha"] == a)]
        if sub_d.empty:
            sub_d = base[(base["encoding"] == "full") & (base["scenario"] == "default") & (base["alpha"] == a)]

        if sub_s.empty or sub_d.empty or metric not in sub_s.columns:
            means.append(np.nan)
            stds.append(np.nan)
            continue

        merged = pd.merge(
            sub_s[["seed", metric]],
            sub_d[["seed", metric]],
            on="seed",
            suffixes=("_s", "_d"),
        )
        diffs = (merged[f"{metric}_s"] - merged[f"{metric}_d"]).dropna().to_numpy(dtype=float)
        if len(diffs) > 0:
            means.append(float(np.mean(diffs)))
            stds.append(float(np.std(diffs, ddof=1)) if len(diffs) > 1 else 0.0)
        else:
            means.append(np.nan)
            stds.append(np.nan)

    return np.array(means, dtype=float), np.array(stds, dtype=float)


def get_warm_series(
    df: pd.DataFrame,
    model: str,
    k_val: int,
    encoding: str,
    metric: str,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mengambil rata-rata & SD (5-fold) sepanjang alpha untuk jalur warm."""
    base = df[(df["path"] == "warm") & (df["model"] == model) & (df["k"] == k_val) & (df["variant"] == "-")]
    # Jika terdapat lebih dari satu scenario di warm, pilih yang utama (profil penuh / '-')
    if "scenario" in base.columns and base["scenario"].nunique() > 1:
        for preferred in ["-", "gender_age_occ", "all", "default"]:
            if (base["scenario"] == preferred).any():
                # Jangan buang alpha=0 bila scenario alpha=0 berbeda label
                base_a0 = base[base["alpha"] == 0]
                base_gt = base[(base["alpha"] > 0) & (base["scenario"] == preferred)]
                base = pd.concat([base_a0, base_gt], ignore_index=True)
                break

    means, stds = [], []
    for a in ALPHAS:
        sub = base[(base["encoding"] == encoding) & (base["alpha"] == a)]
        if a == 0 and sub.empty:
            sub = base[(base["encoding"] == "full") & (base["alpha"] == 0)]
        vals = sub[metric].dropna().to_numpy(dtype=float) if metric in sub.columns else np.array([])
        if len(vals) > 0:
            means.append(float(np.mean(vals)))
            stds.append(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0)
        else:
            means.append(np.nan)
            stds.append(np.nan)

    return np.array(means, dtype=float), np.array(stds, dtype=float)


def compute_shared_ylim(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    encodings: List[str],
    metric: str,
    is_delta: bool = False,
    baseline_val: Optional[float] = None,
    pad_frac: float = 0.08,
) -> Tuple[float, float]:
    """Menghitung batas sumbu Y bersama agar plot full dan member5 100% sebanding."""
    vals: List[float] = []
    for enc in encodings:
        for model in ["SVD", "NMF"]:
            k_val = k_selected[model]
            for sc in ALL_SCENARIOS:
                if is_delta:
                    m, _ = get_cold_delta_series(df, model, k_val, enc, sc, metric)
                else:
                    m, _ = get_cold_series(df, model, k_val, enc, sc, metric)
                vals.extend([v for v in m if np.isfinite(v)])

    if baseline_val is not None and np.isfinite(baseline_val) and not is_delta:
        vals.append(baseline_val)
    if is_delta:
        vals.append(0.0)

    if not vals:
        return (0.0, 1.0)
    vmin, vmax = min(vals), max(vals)
    span = max(vmax - vmin, 1e-4)
    return (vmin - pad_frac * span, vmax + pad_frac * span)


# =============================================================================
# 4. FUNGSI PLOTTING (PNG 300 DPI, TATA LETAK BEBAS OVERLAP)
# =============================================================================
def save_fig(fig: plt.Figure, out_path: Path) -> None:
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.20, facecolor="white")
    plt.close(fig)
    print(f"  [OK] {out_path.name}")


def plot_grid_2x2_cold(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    encoding: str,
    metric: str,
    ylabel: str,
    title_main: str,
    out_path: Path,
    ylim: Tuple[float, float],
    is_delta: bool = False,
    baseline_val: Optional[float] = None,
) -> None:
    """
    Grid 2x2:
      Baris 1: SVD (k terpilih) | Baris 2: NMF (k terpilih)
      Kolom 1: Atribut Tunggal  | Kolom 2: Atribut Gabungan
    """
    fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.8), sharex=True, sharey=True)

    col_configs = [
        ("Atribut Tunggal vs Default", SINGLE_SCENARIOS),
        ("Atribut Gabungan vs Default", COMBO_SCENARIOS),
    ]
    models = ["SVD", "NMF"]

    for r, model in enumerate(models):
        k_val = k_selected[model]
        for c, (col_title, scenarios) in enumerate(col_configs):
            ax = axes[r, c]

            if is_delta:
                ax.axhline(0.0, color="#111111", ls="--", lw=1.4, zorder=2)
            elif baseline_val is not None and np.isfinite(baseline_val):
                ax.axhline(
                    baseline_val,
                    color="#666666",
                    ls=(0, (3, 1.5, 1, 1.5)),
                    lw=1.4,
                    zorder=2,
                )

            for sc in scenarios:
                if is_delta and sc == "default":
                    continue
                st = SCENARIO_STYLE[sc]
                if is_delta:
                    means, _ = get_cold_delta_series(df, model, k_val, encoding, sc, metric)
                else:
                    means, _ = get_cold_series(df, model, k_val, encoding, sc, metric)

                ax.plot(
                    X_POS,
                    means,
                    color=st["color"],
                    linestyle=st["ls"],
                    marker=st["marker"],
                    linewidth=st["lw"],
                    markersize=st["ms"],
                    zorder=st["z"],
                )

            ax.set_title(f"{model} (k={k_val}) — {col_title}", pad=8)
            ax.set_xticks(X_POS)
            ax.set_xticklabels(ALPHA_LABELS)
            ax.set_ylim(ylim)
            ax.margins(x=0.05)

            if c == 0:
                ax.set_ylabel(ylabel, labelpad=8)
            if r == 1:
                ax.set_xlabel(r"Bobot Replikasi Demografi ($\alpha$)", labelpad=8)

    # Legenda global di bawah grafik (tidak pernah menutupi kurva)
    legend_handles = []
    for sc in ALL_SCENARIOS:
        if is_delta and sc == "default":
            legend_handles.append(
                Line2D([0], [0], color="#111111", ls="--", lw=1.6, label="Garis Referensi Default (Δ = 0)")
            )
            continue
        st = SCENARIO_STYLE[sc]
        legend_handles.append(
            Line2D(
                [0],
                [0],
                color=st["color"],
                ls=st["ls"],
                marker=st["marker"],
                lw=st["lw"],
                ms=st["ms"],
                label=SCENARIO_LABELS[sc],
            )
        )
    if (not is_delta) and baseline_val is not None and np.isfinite(baseline_val):
        legend_handles.append(
            Line2D(
                [0],
                [0],
                color="#666666",
                ls=(0, (3, 1.5, 1, 1.5)),
                lw=1.5,
                label=f"BaselineOnly / Bias-only ({baseline_val:.4f})",
            )
        )

    enc_label = ENCODING_LABELS.get(encoding, encoding)
    fig.suptitle(f"{title_main} — {enc_label}", y=0.985)
    fig.text(
        0.5,
        0.942,
        "Jalur Pengguna Baru (Cold-Start) | Rata-rata 5-fold CV | Skala sumbu Y diseragamkan antar encoding",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#444444",
    )

    fig.subplots_adjust(left=0.08, right=0.98, top=0.885, bottom=0.175, hspace=0.28, wspace=0.10)
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=5 if len(legend_handles) > 8 else 4,
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#CCCCCC",
        columnspacing=1.2,
        handlelength=2.4,
    )
    save_fig(fig, out_path)


def plot_a3_head2head_encoding(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    baselines: Dict[str, Dict[str, float]],
    out_path: Path,
) -> None:
    """
    Plot A3: Perbandingan Head-to-Head encoding full vs member5 vs membermean
    pada profil lengkap (Gender+Usia+Pekerjaan) dan Default, lengkap dengan error bar (±1 SD).
    """
    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.8), sharex=True)
    row_specs = [
        ("mae", "MAE (lebih kecil lebih baik)", baselines["cold"].get("mae")),
        ("gap_gender", r"Gap Gender $\Delta_G$ = |MAE F − MAE M|", baselines["cold"].get("gap_gender")),
    ]
    models = ["SVD", "NMF"]

    for r, (metric, ylabel, bl_val) in enumerate(row_specs):
        # Samakan skala Y kiri-kanan untuk metrik yang sama
        all_lo, all_hi = [], []
        for c, model in enumerate(models):
            ax = axes[r, c]
            k_val = k_selected[model]

            # Referensi Default (encoding full sebagai garis dasar)
            d_mean, _ = get_cold_series(df, model, k_val, "full", "default", metric)
            ax.plot(
                X_POS,
                d_mean,
                color="#222222",
                ls="-.",
                marker="d",
                lw=1.7,
                ms=4.8,
                alpha=0.85,
                zorder=2,
            )
            all_lo.extend(d_mean[np.isfinite(d_mean)])
            all_hi.extend(d_mean[np.isfinite(d_mean)])

            if bl_val is not None and np.isfinite(bl_val):
                ax.axhline(bl_val, color="#777777", ls=(0, (2, 2)), lw=1.3, zorder=1)
                all_lo.append(bl_val)
                all_hi.append(bl_val)

            # 3 encoding untuk profil lengkap Gender+Usia+Pekerjaan
            for enc in ["full", "member5", "membermean"]:
                st = ENCODING_STYLE[enc]
                means, stds = get_cold_series(df, model, k_val, enc, "gender_age_occ", metric)
                if np.all(np.isnan(means)):
                    continue
                ax.errorbar(
                    X_POS + st["dx"],
                    means,
                    yerr=stds,
                    color=st["color"],
                    linestyle=st["ls"],
                    marker=st["marker"],
                    linewidth=st["lw"],
                    markersize=st["ms"],
                    capsize=3.2,
                    elinewidth=1.2,
                    alpha=0.95,
                    zorder=4,
                )
                valid = np.isfinite(means) & np.isfinite(stds)
                all_lo.extend((means[valid] - stds[valid]).tolist())
                all_hi.extend((means[valid] + stds[valid]).tolist())

            ax.set_title(f"{model} (k={k_val}) — {'MAE' if metric == 'mae' else 'Disparitas Gender'}", pad=8)
            ax.set_xticks(X_POS)
            ax.set_xticklabels(ALPHA_LABELS)
            ax.margins(x=0.07)
            if c == 0:
                ax.set_ylabel(ylabel, labelpad=8)
            if r == 1:
                ax.set_xlabel(r"Bobot Replikasi Demografi ($\alpha$)", labelpad=8)

        if all_lo and all_hi:
            lo, hi = min(all_lo), max(all_hi)
            pad = max(hi - lo, 1e-4) * 0.10
            for c in range(2):
                axes[r, c].set_ylim(lo - pad, hi + pad)

    legend_handles = [
        Line2D([0], [0], color=ENCODING_STYLE[e]["color"], ls=ENCODING_STYLE[e]["ls"],
               marker=ENCODING_STYLE[e]["marker"], lw=2.2, ms=6.0,
               label=f"Profil Lengkap — {ENCODING_LABELS[e]}")
        for e in ["full", "member5", "membermean"]
    ]
    legend_handles.append(
        Line2D([0], [0], color="#222222", ls="-.", marker="d", lw=1.7, ms=5.0,
               label="Default (Tanpa Demografi)")
    )
    legend_handles.append(
        Line2D([0], [0], color="#777777", ls=(0, (2, 2)), lw=1.4,
               label="BaselineOnly (Bias-only)")
    )

    fig.suptitle("Perbandingan Head-to-Head Encoding: full vs member5 vs membermean (Cold-Start)", y=0.985)
    fig.text(
        0.5,
        0.942,
        "Profil Lengkap (Gender + Usia + Pekerjaan) | Rata-rata ± 1 SD lintas 5 fold (offset horizontal kecil agar error bar tidak bertumpuk)",
        ha="center",
        va="center",
        fontsize=9.3,
        color="#444444",
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.885, bottom=0.165, hspace=0.30, wspace=0.14)
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=3,
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#CCCCCC",
        columnspacing=1.4,
        handlelength=2.4,
    )
    save_fig(fig, out_path)


def plot_b2_heatmap_delta(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    alpha_target: int,
    out_path: Path,
) -> None:
    """
    Plot B2: Heatmap Ringkasan Selisih terhadap Default (Delta = Kategori - Default)
    pada 7 skenario non-default × 4 metrik (MAE, Gap Gender, Gap Usia, Gap Pekerjaan).
    Grid 2x2: SVD/NMF × (full | member5).
    """
    metrics = ["mae", "gap_gender", "gap_age_ref", "gap_occ"]
    metric_labels = ["Δ MAE", "Δ Gap\nGender", "Δ Gap\nUsia", "Δ Gap\nPekerjaan"]
    row_labels = [SCENARIO_SHORT[s] for s in NON_DEFAULT_SCENARIOS]

    # Kumpulkan matriks untuk 4 panel agar normalisasi warna seragam per metrik atau global
    matrices: Dict[Tuple[str, str], np.ndarray] = {}
    all_vals: List[float] = []
    alpha_idx = ALPHAS.index(alpha_target)

    for model in ["SVD", "NMF"]:
        k_val = k_selected[model]
        for enc in ["full", "member5"]:
            mat = np.full((len(NON_DEFAULT_SCENARIOS), len(metrics)), np.nan)
            for i, sc in enumerate(NON_DEFAULT_SCENARIOS):
                for j, m in enumerate(metrics):
                    d_means, _ = get_cold_delta_series(df, model, k_val, enc, sc, m)
                    mat[i, j] = d_means[alpha_idx]
                    if np.isfinite(mat[i, j]):
                        all_vals.append(float(mat[i, j]))
            matrices[(model, enc)] = mat

    abs_max = max((abs(v) for v in all_vals), default=0.05)
    abs_max = max(abs_max, 1e-3)
    norm = TwoSlopeNorm(vmin=-abs_max, vcenter=0.0, vmax=abs_max)
    cmap = plt.get_cmap("RdBu_r")

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.6))
    im = None

    for r, model in enumerate(["SVD", "NMF"]):
        k_val = k_selected[model]
        for c, enc in enumerate(["full", "member5"]):
            ax = axes[r, c]
            ax.grid(False)
            mat = matrices[(model, enc)]
            im = ax.imshow(mat, cmap=cmap, norm=norm, aspect="auto")

            ax.set_xticks(np.arange(len(metrics)))
            ax.set_xticklabels(metric_labels, fontsize=9.5)
            ax.set_yticks(np.arange(len(NON_DEFAULT_SCENARIOS)))
            if c == 0:
                ax.set_yticklabels(row_labels, fontsize=9.5)
            else:
                ax.set_yticklabels([])

            ax.set_title(f"{model} (k={k_val}) — {ENCODING_LABELS[enc]}", pad=10)

            # Tulis angka di setiap sel dengan kontras warna otomatis
            for i in range(mat.shape[0]):
                for j in range(mat.shape[1]):
                    val = mat[i, j]
                    if np.isfinite(val):
                        txt_color = "white" if abs(val) > 0.52 * abs_max else "#111111"
                        ax.text(
                            j,
                            i,
                            f"{val:+.4f}",
                            ha="center",
                            va="center",
                            fontsize=8.8,
                            fontweight="bold" if abs(val) > 0.25 * abs_max else "normal",
                            color=txt_color,
                        )
                    else:
                        ax.text(j, i, "N/A", ha="center", va="center", fontsize=8.5, color="#666666")

            # Garis pemisah tipis antar sel
            ax.set_xticks(np.arange(-0.5, len(metrics), 1), minor=True)
            ax.set_yticks(np.arange(-0.5, len(NON_DEFAULT_SCENARIOS), 1), minor=True)
            ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2)
            ax.tick_params(which="minor", bottom=False, left=False)

    fig.suptitle(f"Peta Ringkasan Perubahan Akurasi & Bias terhadap Default (α = {alpha_target})", y=0.98)
    fig.text(
        0.5,
        0.942,
        "Nilai = Metrik Kategori − Metrik Default (5-fold) | Biru (negatif) = error/bias turun (membaik) | Merah (positif) = error/bias naik (memburuk)",
        ha="center",
        va="center",
        fontsize=9.3,
        color="#444444",
    )

    fig.subplots_adjust(left=0.14, right=0.88, top=0.89, bottom=0.07, hspace=0.30, wspace=0.08)
    cbar_ax = fig.add_axes([0.905, 0.14, 0.022, 0.70])
    cbar = fig.colorbar(im, cax=cbar_ax)
    cbar.set_label("Selisih terhadap Default (Satuan MAE)", fontsize=9.8, labelpad=10)
    save_fig(fig, out_path)


def plot_c1_tradeoff_scatter(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    alpha_target: int,
    out_path: Path,
) -> None:
    """
    Plot C1: Peta Trade-off Akurasi (MAE) vs Keadilan (Gap Gender & Gap Usia) pada alpha terpilih.
    Marker penuh = full encoding, marker berongga (putih) = member5 encoding,
    dihubungkan garis panah tipis full -> member5 sehingga ZERO text overlap di area plot!
    """
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.2))
    alpha_idx = ALPHAS.index(alpha_target)
    bias_specs = [
        ("gap_gender", r"Gap Gender $\Delta_G$ (lebih kecil lebih adil)"),
        ("gap_age_ref", r"Gap Usia $\Delta_A$ (lebih kecil lebih adil)"),
    ]

    for r, (b_metric, b_ylabel) in enumerate(bias_specs):
        for c, model in enumerate(["SVD", "NMF"]):
            ax = axes[r, c]
            k_val = k_selected[model]

            # Titik referensi Default (alpha = 0)
            def_x, _ = get_cold_series(df, model, k_val, "full", "default", "mae")
            def_y, _ = get_cold_series(df, model, k_val, "full", "default", b_metric)
            ax.scatter(
                def_x[0],
                def_y[0],
                color="#111111",
                marker="o",
                s=95,
                zorder=7,
                edgecolors="#111111",
                linewidths=1.4,
            )

            for sc in NON_DEFAULT_SCENARIOS:
                st = SCENARIO_STYLE[sc]
                fx, _ = get_cold_series(df, model, k_val, "full", sc, "mae")
                fy, _ = get_cold_series(df, model, k_val, "full", sc, b_metric)
                mx, _ = get_cold_series(df, model, k_val, "member5", sc, "mae")
                my, _ = get_cold_series(df, model, k_val, "member5", sc, b_metric)

                x1, y1 = fx[alpha_idx], fy[alpha_idx]
                x2, y2 = mx[alpha_idx], my[alpha_idx]

                # Garis pergeseran full -> member5
                if np.isfinite(x1) and np.isfinite(y1) and np.isfinite(x2) and np.isfinite(y2):
                    ax.annotate(
                        "",
                        xy=(x2, y2),
                        xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="->", color=st["color"], lw=1.0, alpha=0.55),
                        zorder=2,
                    )

                ms_area = 115 if sc == "gender_age_occ" else 72
                if np.isfinite(x1) and np.isfinite(y1):
                    ax.scatter(
                        x1, y1,
                        color=st["color"],
                        marker=st["marker"],
                        s=ms_area,
                        edgecolors="#111111",
                        linewidths=0.7,
                        zorder=5,
                    )
                if np.isfinite(x2) and np.isfinite(y2):
                    ax.scatter(
                        x2, y2,
                        facecolors="white",
                        edgecolors=st["color"],
                        marker=st["marker"],
                        s=ms_area,
                        linewidths=1.8,
                        zorder=6,
                    )

            ax.set_title(
                f"{model} (k={k_val}) — MAE vs {'Gap Gender' if b_metric == 'gap_gender' else 'Gap Usia'}",
                pad=8,
            )
            ax.margins(x=0.10, y=0.12)
            # Indikator zona ideal di sudut kiri bawah (menggunakan koordinat axes agar rapi)
            ax.text(
                0.025,
                0.04,
                "↙ Zona Ideal\n(Error & Bias Rendah)",
                transform=ax.transAxes,
                fontsize=8.2,
                color="#2E7D32",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#E8F5E9", edgecolor="#81C784", alpha=0.85),
                zorder=1,
            )

            if c == 0:
                ax.set_ylabel(b_ylabel, labelpad=8)
            if r == 1:
                ax.set_xlabel("MAE Pengguna Baru (lebih kecil lebih akurat)", labelpad=8)

    # Legenda 2 baris: kategori warna/marker + pembeda isi marker (full vs member5)
    handles_sc = [
        Line2D([0], [0], color="none", marker="o", mfc="#111111", mec="#111111", ms=7.5, label="Default (α=0)")
    ]
    for sc in NON_DEFAULT_SCENARIOS:
        st = SCENARIO_STYLE[sc]
        handles_sc.append(
            Line2D([0], [0], color="none", marker=st["marker"], mfc=st["color"], mec="#111111",
                   ms=8.0 if sc == "gender_age_occ" else 7.0, label=SCENARIO_SHORT[sc])
        )
    handles_sc.extend(
        [
            Line2D([0], [0], color="none", marker="s", mfc="#555555", mec="#111111", ms=7.0,
                   label="Marker Penuh = full (5 vs 1)"),
            Line2D([0], [0], color="none", marker="s", mfc="white", mec="#555555", mew=1.8, ms=7.0,
                   label="Marker Kosong = member5 (panah: full → member5)"),
        ]
    )

    fig.suptitle(f"Peta Trade-off Akurasi vs Keadilan (Cold-Start, α = {alpha_target})", y=0.985)
    fig.text(
        0.5,
        0.945,
        "Perbandingan 8 kategori profil antara encoding full dan member5 (rata-rata 5-fold CV)",
        ha="center",
        va="center",
        fontsize=9.4,
        color="#444444",
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.89, bottom=0.175, hspace=0.28, wspace=0.16)
    fig.legend(
        handles=handles_sc,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=5,
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#CCCCCC",
        columnspacing=1.1,
    )
    save_fig(fig, out_path)


def plot_c2_subgroup_breakdown(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    alpha_target: int,
    out_path: Path,
) -> None:
    """
    Plot C2: Grouped Bar Chart MAE per Subkelompok Demografis (Gender, Usia, Pekerjaan)
    membandingkan Default (α=0), Profil Lengkap full (α=8), dan Profil Lengkap member5 (α=8).
    """
    fig, axes = plt.subplots(3, 2, figsize=(14.2, 12.6))

    group_specs = [
        ("Gender", [("F", "mae_g_F"), ("M", "mae_g_M")], 0),
        ("Kelompok Usia", [(g, f"mae_u_{g}") for g in AGE_ORDER], 22),
        ("Kelompok Pekerjaan (ISCO-08)", [(g, f"mae_o_{g}") for g in OCC_ORDER], 20),
    ]
    bar_configs = [
        ("Default (α=0)", "full", "default", 0, "#555555"),
        (f"Profil Lengkap — full (α={alpha_target})", "full", "gender_age_occ", alpha_target, "#D55E00"),
        (f"Profil Lengkap — member5 (α={alpha_target})", "member5", "gender_age_occ", alpha_target, "#0072B2"),
    ]

    for r, (g_title, cols, rot) in enumerate(group_specs):
        row_vals: List[float] = []
        for c, model in enumerate(["SVD", "NMF"]):
            ax = axes[r, c]
            k_val = k_selected[model]
            base = df[
                (df["path"] == "cold")
                & (df["model"] == model)
                & (df["k"] == k_val)
                & (df["variant"] == "-")
            ]

            n_groups = len(cols)
            x = np.arange(n_groups)
            width = 0.26

            for idx, (label, enc, sc, a_val, color) in enumerate(bar_configs):
                sub = base[(base["encoding"] == enc) & (base["scenario"] == sc) & (base["alpha"] == a_val)]
                means, stds = [], []
                for _, col_name in cols:
                    vals = sub[col_name].dropna().to_numpy(dtype=float) if col_name in sub.columns else np.array([])
                    if len(vals) > 0:
                        means.append(float(np.mean(vals)))
                        stds.append(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0)
                    else:
                        means.append(np.nan)
                        stds.append(0.0)

                offset = (idx - 1) * width
                ax.bar(
                    x + offset,
                    means,
                    width=width,
                    yerr=stds,
                    color=color,
                    alpha=0.90,
                    edgecolor="#222222",
                    linewidth=0.6,
                    capsize=2.5,
                    error_kw={"elinewidth": 1.0},
                    label=label if (r == 0 and c == 0) else None,
                )
                valid_hi = [m + s for m, s in zip(means, stds) if np.isfinite(m)]
                valid_lo = [m - s for m, s in zip(means, stds) if np.isfinite(m)]
                row_vals.extend(valid_hi + valid_lo)

            ax.set_title(f"{model} (k={k_val}) — Breakdown {g_title}", pad=8)
            ax.set_xticks(x)
            labels_x = [lbl for lbl, _ in cols]
            if rot > 0:
                ax.set_xticklabels(labels_x, rotation=rot, ha="right")
            else:
                ax.set_xticklabels(labels_x, rotation=0, ha="center")
            if c == 0:
                ax.set_ylabel("MAE Subkelompok", labelpad=8)

        # Samakan rentang Y antara SVD dan NMF di baris yang sama
        if row_vals:
            lo = max(0.0, min(row_vals) - 0.04)
            hi = max(row_vals) + 0.04
            for c in range(2):
                axes[r, c].set_ylim(lo, hi)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.suptitle(f"Breakdown MAE per Subkelompok Demografis (Cold-Start, α = {alpha_target})", y=0.985)
    fig.text(
        0.5,
        0.955,
        "Perbandingan Default vs Profil Lengkap (full & member5) | Tinggi batang = rata-rata 5-fold, error bar = ± 1 SD",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#444444",
    )
    fig.subplots_adjust(left=0.07, right=0.98, top=0.915, bottom=0.11, hspace=0.48, wspace=0.14)
    fig.legend(
        handles=handles,
        labels=labels,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.012),
        ncol=3,
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#CCCCCC",
        columnspacing=1.5,
    )
    save_fig(fig, out_path)


def plot_d1_warm_summary(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    baselines: Dict[str, Dict[str, float]],
    out_path: Path,
) -> None:
    """
    Plot D1: Ringkasan Jalur Pengguna Lama (Warm-Start) — full vs member5 vs membermean.
    Grid 2x3: (SVD k=20, NMF k=200) × (MAE, Gap Gender, Amplifikasi Genre Gender).
    """
    fig, axes = plt.subplots(2, 3, figsize=(15.0, 8.6), sharex=True)
    col_specs = [
        ("mae", "MAE", "Akurasi (MAE)", baselines["warm"].get("mae")),
        ("gap_gender", r"$\Delta_G$ = |MAE F − MAE M|", "Disparitas Gender", baselines["warm"].get("gap_gender")),
        ("amp_gender_unified", r"Amplifikasi Genre $A(\alpha)$", "Amplifikasi Genre Gender", None),
    ]

    for c, (metric, ylabel, col_title, bl_val) in enumerate(col_specs):
        col_lo, col_hi = [], []
        for r, model in enumerate(["SVD", "NMF"]):
            ax = axes[r, c]
            k_val = k_selected[model]

            if bl_val is not None and np.isfinite(bl_val):
                ax.axhline(bl_val, color="#777777", ls=(0, (2, 2)), lw=1.3, zorder=1)
                col_lo.append(bl_val)
                col_hi.append(bl_val)
            if metric == "amp_gender_unified":
                ax.axhline(0.0, color="#333333", ls="--", lw=1.0, zorder=1)
                col_lo.append(0.0)
                col_hi.append(0.0)

            for enc in ["full", "member5", "membermean"]:
                st = ENCODING_STYLE[enc]
                means, stds = get_warm_series(df, model, k_val, enc, metric)
                if np.all(np.isnan(means)):
                    continue
                ax.errorbar(
                    X_POS + st["dx"],
                    means,
                    yerr=stds,
                    color=st["color"],
                    linestyle=st["ls"],
                    marker=st["marker"],
                    linewidth=st["lw"],
                    markersize=st["ms"],
                    capsize=3.0,
                    elinewidth=1.1,
                    zorder=4,
                )
                valid = np.isfinite(means) & np.isfinite(stds)
                col_lo.extend((means[valid] - stds[valid]).tolist())
                col_hi.extend((means[valid] + stds[valid]).tolist())

            ax.set_title(f"{model} (k={k_val}) — {col_title}", pad=8)
            ax.set_xticks(X_POS)
            ax.set_xticklabels(ALPHA_LABELS)
            ax.margins(x=0.07)
            ax.set_ylabel(ylabel, labelpad=6)
            if r == 1:
                ax.set_xlabel(r"Bobot Replikasi Demografi ($\alpha$)", labelpad=8)

        # Samakan skala Y antar baris (SVD vs NMF) untuk metrik yang sama
        if col_lo and col_hi:
            lo, hi = min(col_lo), max(col_hi)
            pad = max(hi - lo, 1e-4) * 0.10
            for r in range(2):
                axes[r, c].set_ylim(lo - pad, hi + pad)

    legend_handles = [
        Line2D([0], [0], color=ENCODING_STYLE[e]["color"], ls=ENCODING_STYLE[e]["ls"],
               marker=ENCODING_STYLE[e]["marker"], lw=2.2, ms=6.0, label=ENCODING_LABELS[e])
        for e in ["full", "member5", "membermean"]
    ]
    legend_handles.append(
        Line2D([0], [0], color="#777777", ls=(0, (2, 2)), lw=1.4, label="BaselineOnly (Bias-only)")
    )

    fig.suptitle("Ringkasan Jalur Pengguna Lama (Warm-Start): Perbandingan Encoding terhadap α", y=0.985)
    fig.text(
        0.5,
        0.942,
        "Menunjukkan konsistensi keunggulan member-only pada pengguna aktif (Rata-rata ± 1 SD lintas 5 fold)",
        ha="center",
        va="center",
        fontsize=9.4,
        color="#444444",
    )
    fig.subplots_adjust(left=0.065, right=0.985, top=0.885, bottom=0.165, hspace=0.30, wspace=0.28)
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.015),
        ncol=4,
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#CCCCCC",
        columnspacing=1.5,
        handlelength=2.4,
    )
    save_fig(fig, out_path)


# =============================================================================
# 5. EKSPOR TABEL CSV & DOKUMENTASI MARKDOWN UNTUK BAB 4 SKRIPSI
# =============================================================================
def export_tables_and_notes(
    df: pd.DataFrame,
    k_selected: Dict[str, int],
    table_dir: Path,
) -> None:
    metrics_export = [
        "mae",
        "rmse",
        "gap_gender",
        "gap_age_ref",
        "gap_occ",
        "p10",
        "amp_gender_unified",
        "dp_g",
        "dp_u",
        "dp_o",
    ]

    # 1. Tabel Mean ± SD Cold-Start (8 kategori × 3 encoding × 5 alpha)
    rows_mean = []
    rows_delta = []
    for model in ["SVD", "NMF"]:
        k_val = k_selected[model]
        for enc in ["full", "member5", "membermean"]:
            for sc in ALL_SCENARIOS:
                for idx, a in enumerate(ALPHAS):
                    row_m = {
                        "model": model,
                        "k": k_val,
                        "encoding": enc,
                        "scenario": sc,
                        "scenario_label": SCENARIO_LABELS[sc],
                        "alpha": a,
                    }
                    row_d = dict(row_m)
                    has_any = False
                    for m in metrics_export:
                        ms, ss = get_cold_series(df, model, k_val, enc, sc, m)
                        if np.isfinite(ms[idx]):
                            has_any = True
                        row_m[f"{m}_mean"] = round(float(ms[idx]), 5) if np.isfinite(ms[idx]) else np.nan
                        row_m[f"{m}_sd"] = round(float(ss[idx]), 5) if np.isfinite(ss[idx]) else np.nan

                        dm, ds = get_cold_delta_series(df, model, k_val, enc, sc, m)
                        row_d[f"delta_{m}_mean"] = round(float(dm[idx]), 5) if np.isfinite(dm[idx]) else np.nan
                        row_d[f"delta_{m}_sd"] = round(float(ds[idx]), 5) if np.isfinite(ds[idx]) else np.nan

                    if has_any:
                        rows_mean.append(row_m)
                        if sc != "default":
                            rows_delta.append(row_d)

    df_mean = pd.DataFrame(rows_mean)
    df_delta = pd.DataFrame(rows_delta)
    df_mean.to_csv(table_dir / "tabel_cold_8kategori_mean_sd.csv", index=False)
    df_delta.to_csv(table_dir / "tabel_cold_delta_vs_default.csv", index=False)

    # 2. Tabel Breakdown Subkelompok (alpha = 8 vs Default alpha = 0)
    sub_cols = (
        [("Gender", "F", "mae_g_F"), ("Gender", "M", "mae_g_M")]
        + [("Usia", g, f"mae_u_{g}") for g in AGE_ORDER]
        + [("Pekerjaan", g, f"mae_o_{g}") for g in OCC_ORDER]
    )
    rows_sub = []
    for model in ["SVD", "NMF"]:
        k_val = k_selected[model]
        base = df[(df["path"] == "cold") & (df["model"] == model) & (df["k"] == k_val) & (df["variant"] == "-")]
        for cfg_name, enc, sc, a_val in [
            ("Default (alpha=0)", "full", "default", 0),
            ("Lengkap full (alpha=8)", "full", "gender_age_occ", 8),
            ("Lengkap member5 (alpha=8)", "member5", "gender_age_occ", 8),
            ("Lengkap membermean (alpha=8)", "membermean", "gender_age_occ", 8),
        ]:
            sub = base[(base["encoding"] == enc) & (base["scenario"] == sc) & (base["alpha"] == a_val)]
            for attr, grp, col_name in sub_cols:
                vals = sub[col_name].dropna().to_numpy(dtype=float) if col_name in sub.columns else np.array([])
                rows_sub.append(
                    {
                        "model": model,
                        "k": k_val,
                        "konfigurasi": cfg_name,
                        "atribut": attr,
                        "subkelompok": grp,
                        "mae_mean": round(float(np.mean(vals)), 5) if len(vals) > 0 else np.nan,
                        "mae_sd": round(float(np.std(vals, ddof=1)), 5) if len(vals) > 1 else np.nan,
                    }
                )
    pd.DataFrame(rows_sub).to_csv(table_dir / "tabel_cold_subkelompok_alpha8.csv", index=False)

    # 3. Tabel Jalur Warm (full vs member5 vs membermean)
    rows_warm = []
    for model in ["SVD", "NMF"]:
        k_val = k_selected[model]
        for enc in ["full", "member5", "membermean"]:
            for idx, a in enumerate(ALPHAS):
                rw = {"model": model, "k": k_val, "encoding": enc, "alpha": a}
                for m in ["mae", "rmse", "gap_gender", "gap_age_ref", "gap_occ", "p10", "amp_gender_unified"]:
                    ms, ss = get_warm_series(df, model, k_val, enc, m)
                    rw[f"{m}_mean"] = round(float(ms[idx]), 5) if np.isfinite(ms[idx]) else np.nan
                    rw[f"{m}_sd"] = round(float(ss[idx]), 5) if np.isfinite(ss[idx]) else np.nan
                rows_warm.append(rw)
    pd.DataFrame(rows_warm).to_csv(table_dir / "tabel_warm_perbandingan_encoding.csv", index=False)

    # 4. File Markdown ringkasan penjelasan alpha + daftar caption gambar untuk Bab 4
    md_text = f"""# Panduan Narasi Grafik & Daftar Caption — Skripsi Opsi C v3

## Penjelasan Singkat Parameter Alpha ($\\alpha$) untuk Bimbingan / Bab 3 & 4

Parameter $\\alpha \\in \\{{0, 1, 2, 4, 8\\}}$ adalah **bobot replikasi demografi** (*pseudo-item weighting*), yaitu berapa kali setiap entri atribut demografi pengguna diduplikasi ke dalam matriks rating latih.

* Proporsi bobot demografi terhadap total data pengguna dengan $n_u$ rating film asli adalah $w_u = \\frac{{c\\alpha}}{{n_u + c\\alpha}}$ ($c=14$ pada encoding `full`, $c=3$ pada encoding `member5`/`membermean`).
* **Analogi sederhana:** $\\alpha$ berfungsi seperti kenop pengatur seberapa kuat model memprioritaskan profil demografi dibanding riwayat tontonan film.
  * Pada $\\alpha=0$, demografi tidak dipakai sama sekali (0%).
  * Pada $\\alpha=1$ (encoding `full`, median 96 rating film/pengguna), bobot demografi sekitar 12.7%.
  * Pada $\\alpha=8$ (encoding `full`), bobot demografi mencapai 53.8% (lebih besar daripada riwayat tontonan film asli).

## Daftar Gambar yang Dihasilkan (`outputs/figures/skripsi_v3/`)

1. `A1_mae_8kategori_full.png` & `A1_mae_8kategori_member5.png` — Perbandingan MAE 8 kategori profil pengguna baru terhadap `Default` dan `BaselineOnly` (SVD $k={k_selected['SVD']}$, NMF $k={k_selected['NMF']}$).
2. `A2_delta_mae_full.png` & `A2_delta_mae_member5.png` — Selisih MAE terhadap `Default` ($\\Delta\\text{{MAE}} = \\text{{MAE}}_{{\\text{{kategori}}}} - \\text{{MAE}}_{{\\text{{default}}}}$) sepanjang $\\alpha$.
3. `A3_head2head_encoding_cold.png` — Perbandingan langsung *encoding* `full` vs `member5` vs `membermean` pada profil lengkap (MAE & Gap Gender $\\pm 1$ SD).
4. `B1_gap_gender_full.png` & `B1_gap_gender_member5.png` — Disparitas MAE Gender ($\\Delta_G$) 8 kategori terhadap $\\alpha$.
5. `B1_gap_age_full.png` & `B1_gap_age_member5.png` — Disparitas MAE Usia ($\\Delta_A$) 8 kategori terhadap $\\alpha$.
6. `B1_gap_occ_full.png` & `B1_gap_occ_member5.png` — Disparitas MAE Kelompok Pekerjaan ($\\Delta_O$) 8 kategori terhadap $\\alpha$.
7. `B2_heatmap_delta_alpha1.png` & `B2_heatmap_delta_alpha8.png` — Heatmap ringkasan perubahan MAE, $\\Delta_G$, $\\Delta_A$, dan $\\Delta_O$ terhadap `Default` pada $\\alpha=1$ dan $\\alpha=8$.
8. `B3_precision10_full.png` & `B3_precision10_member5.png` — Perbandingan Precision@10 untuk 8 kategori terhadap $\\alpha$.
9. `B3_amplifikasi_genre_full.png` & `B3_amplifikasi_genre_member5.png` — Amplifikasi perbedaan genre antar gender $A(\\alpha)$ untuk 8 kategori terhadap $\\alpha$.
10. `C1_tradeoff_mae_vs_bias_alpha8.png` — Peta *trade-off* 2D MAE vs Bias ($\\Delta_G$ dan $\\Delta_A$) membandingkan pergeseran `full` $\\to$ `member5`.
11. `C2_breakdown_subkelompok_alpha8.png` — Rincian MAE per subkelompok (Gender, 7 kelompok usia, 5 kelompok pekerjaan ISCO-08).
12. `D1_ringkasan_warm_encoding.png` — Ringkasan jalur pengguna lama (`warm`) membandingkan `full`, `member5`, dan `membermean` (MAE, $\\Delta_G$, Amplifikasi Genre).
"""
    (table_dir / "ringkasan_skripsi_markdown.md").write_text(md_text, encoding="utf-8")
    print(f"  [OK] Semua tabel CSV & ringkasan Markdown diekspor ke: {table_dir}")


# =============================================================================
# 6. EKSEKUSI UTAMA
# =============================================================================
def run_all_skripsi_plots(project_root: Optional[Path] = None) -> Tuple[Path, Path]:
    setup_matplotlib_style()
    root = resolve_project_root(project_root)
    json_path = root / "outputs" / "hasil_running_opsiC_v3.json"
    fig_dir = root / "outputs" / "figures" / "skripsi_v3"
    table_dir = root / "outputs" / "tables_skripsi"
    fig_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("GENERATOR PLOT & TABEL SKRIPSI — OPSI C v3")
    print("=" * 72)
    print(f"Project root : {root}")
    print(f"Data dir     : {root / 'data' / 'ml-1m'}")
    print(f"JSON input   : {json_path}")
    print(f"Output PNG   : {fig_dir}")
    print(f"Output tabel : {table_dir}")

    data = load_experiment_json(json_path)
    df, k_selected, baselines = prepare_dataframe(data)

    print(f"k terpilih   : {k_selected}")
    print(f"Total baris  : {len(df)} | Encodings: {sorted(df['encoding'].dropna().unique().tolist())}")
    print(f"BaselineOnly : cold={baselines['cold']} | warm={baselines['warm']}")
    print("-" * 72)

    # --- KELOMPOK A: MAE 8 KATEGORI (full vs member5) + HEAD-TO-HEAD ---
    ylim_mae = compute_shared_ylim(
        df, k_selected, ["full", "member5"], "mae", is_delta=False, baseline_val=baselines["cold"].get("mae")
    )
    ylim_dmae = compute_shared_ylim(df, k_selected, ["full", "member5"], "mae", is_delta=True)

    for enc in ["full", "member5"]:
        plot_grid_2x2_cold(
            df, k_selected, enc, "mae",
            ylabel="MAE (lebih kecil lebih akurat)",
            title_main="Perbandingan MAE 8 Kategori terhadap α",
            out_path=fig_dir / f"A1_mae_8kategori_{enc}.png",
            ylim=ylim_mae,
            is_delta=False,
            baseline_val=baselines["cold"].get("mae"),
        )
        plot_grid_2x2_cold(
            df, k_selected, enc, "mae",
            ylabel=r"$\Delta$ MAE (Kategori − Default)",
            title_main="Perubahan MAE Relatif terhadap Default (ΔMAE)",
            out_path=fig_dir / f"A2_delta_mae_{enc}.png",
            ylim=ylim_dmae,
            is_delta=True,
        )

    plot_a3_head2head_encoding(df, k_selected, baselines, fig_dir / "A3_head2head_encoding_cold.png")

    # --- KELOMPOK B: BIAS & DISPARITAS (GAP, HEATMAP, PRECISION@10, AMPLIFIKASI) ---
    bias_plots = [
        ("gap_gender", "gap_gender", r"Gap Gender $\Delta_G$ = |MAE F − MAE M|", "Disparitas MAE Gender 8 Kategori", baselines["cold"].get("gap_gender")),
        ("gap_age_ref", "gap_age", r"Gap Usia $\Delta_A$ = maks(MAE usia − MAE 25-34)", "Disparitas MAE Usia 8 Kategori", None),
        ("gap_occ", "gap_occ", r"Gap Pekerjaan $\Delta_O$ = maks − min MAE", "Disparitas MAE Kelompok Pekerjaan 8 Kategori", None),
    ]
    for col_m, fname, ylabel, title_m, bl_v in bias_plots:
        ylim_b = compute_shared_ylim(df, k_selected, ["full", "member5"], col_m, is_delta=False, baseline_val=bl_v)
        for enc in ["full", "member5"]:
            plot_grid_2x2_cold(
                df, k_selected, enc, col_m,
                ylabel=ylabel,
                title_main=title_m,
                out_path=fig_dir / f"B1_{fname}_{enc}.png",
                ylim=ylim_b,
                is_delta=False,
                baseline_val=bl_v,
            )

    plot_b2_heatmap_delta(df, k_selected, alpha_target=1, out_path=fig_dir / "B2_heatmap_delta_alpha1.png")
    plot_b2_heatmap_delta(df, k_selected, alpha_target=8, out_path=fig_dir / "B2_heatmap_delta_alpha8.png")

    ylim_p10 = compute_shared_ylim(df, k_selected, ["full", "member5"], "p10", is_delta=False)
    ylim_amp = compute_shared_ylim(df, k_selected, ["full", "member5"], "amp_gender_unified", is_delta=False)
    for enc in ["full", "member5"]:
        plot_grid_2x2_cold(
            df, k_selected, enc, "p10",
            ylabel="Precision@10 (lebih besar lebih baik)",
            title_main="Kualitas Daftar Top-10 (Precision@10) 8 Kategori",
            out_path=fig_dir / f"B3_precision10_{enc}.png",
            ylim=ylim_p10,
            is_delta=False,
        )
        plot_grid_2x2_cold(
            df, k_selected, enc, "amp_gender_unified",
            ylabel=r"Amplifikasi Genre Gender $A(\alpha)$",
            title_main="Amplifikasi Perbedaan Genre Antar Gender 8 Kategori",
            out_path=fig_dir / f"B3_amplifikasi_genre_{enc}.png",
            ylim=ylim_amp,
            is_delta=False,
            baseline_val=0.0,
        )

    # --- KELOMPOK C: TRADE-OFF & BREAKDOWN SUBKELOMPOK ---
    plot_c1_tradeoff_scatter(df, k_selected, alpha_target=8, out_path=fig_dir / "C1_tradeoff_mae_vs_bias_alpha8.png")
    plot_c2_subgroup_breakdown(df, k_selected, alpha_target=8, out_path=fig_dir / "C2_breakdown_subkelompok_alpha8.png")

    # --- KELOMPOK D: RINGKASAN JALUR WARM (PENGGUNA LAMA) ---
    plot_d1_warm_summary(df, k_selected, baselines, fig_dir / "D1_ringkasan_warm_encoding.png")

    # --- EKSPOR TABEL CSV & RINGKASAN MARKDOWN ---
    export_tables_and_notes(df, k_selected, table_dir)

    print("=" * 72)
    print(f"SELESAI! Total 20 file PNG (300 DPI) tersimpan di:\n  {fig_dir}")
    print("=" * 72)
    return fig_dir, table_dir


if __name__ == "__main__":
    arg_root = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    run_all_skripsi_plots(arg_root)