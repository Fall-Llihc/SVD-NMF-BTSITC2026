"""
run_bab4_recall.py
==================
Entry point recall Bab 4.

    python -m recall.run_bab4_recall                 # W3 (rerun BaselineOnly), W1, W2, W4, W5
    python -m recall.run_bab4_recall --skip-rerun    # tanpa pelatihan; pakai hasil W3 di disk
    python -m recall.run_bab4_recall --only W3 --folds 0
    python -m recall.run_bab4_recall --only W1,W2

Dari notebook: from recall.run_bab4_recall import main; main(["--skip-rerun"]).
Tidak menjalankan experiment.run_stage dan tidak menulis ke src/, cache_v3.3/, JSON utama,
figures/, maupun tables_skripsi/ (diperiksa dengan sha256 sebelum dan sesudah).
"""
from __future__ import annotations

import argparse
import time
from datetime import datetime, timezone

from recall import io_utils as IO
from src import config as C

ALL = ["W1", "W2", "W3", "W4", "W5"]

FILE_DESC = {
    "README.md": "indeks berkas, cara menjalankan ulang, daftar masalah",
    "manifest.json": "daftar berkas + sha256, waktu, versi pustaka, sha256 JSON utama, cek berkas terlindungi",
    "01_pergroup/pergroup.json": "W1: MAE per kelompok (per fold, rata-rata, SD) dan kesenjangan cara (a) dan (b)",
    "01_pergroup/pergroup_warm.csv": "W1: format panjang, jalur pengguna lama (termasuk BaselineOnly)",
    "01_pergroup/pergroup_cold.csv": "W1: format panjang, jalur pengguna baru, semua kategori input",
    "02_dp_test/dp_test.json": "W2: keluarga F1-DeltaDP (6 uji, Nadeau-Bengio + Holm)",
    "02_dp_test/dp_test.csv": "W2: ringkasan tabel F1-DeltaDP",
    "03_baseline_rerun/baseline_full_summary.csv": "W3: rata-rata dan SD baseline per jalur (MAE, RMSE, gap, DP, P@10)",
    "03_baseline_rerun/baseline_rerun_check.csv": "W3: pemeriksaan kewarasan rerun vs cache_v3.3 (toleransi 1e-6)",
    "04_kombinasi/tables/kombinasi_long.csv": "W4: satu baris per (encoding, kombinasi, kategori, model, alpha, fold) + baseline",
    "04_kombinasi/tables/kombinasi_summary.csv": "W4: rata-rata dan SD per kategori dan per rata-rata tingkat",
    "04_kombinasi/tables/kombinasi_vs_baseline.csv": "W4: selisih model - baseline per fold, IK 95% NB (deskriptif)",
    "04_kombinasi/tables/warm_vs_baseline_alpha0.csv": "W4: pengguna lama alpha = 0 vs baseline",
    "04_kombinasi/captions.md": "W4: draf caption + pola yang terbaca",
    "05_verifikasi_bab4/verifikasi_bab4.md": "W5: verifikasi butir CEK (untuk dibaca)",
    "05_verifikasi_bab4/verifikasi_bab4.json": "W5: verifikasi butir CEK (terstruktur)",
    "logs/run.log": "log jalannya recall (tanpa cap waktu agar dapat dibandingkan)",
}
EXPECTED_FIGS = ["K_mae_full", "K_p10_full", "K_dp_full", "K_ringkasan_alpha1_full",
                 "K_ringkasan_alpha8_full", "K_mae_member5", "K_p10_member5", "K_dp_member5",
                 "W_warm_vs_baseline_alpha0"]


def parse(argv=None):
    p = argparse.ArgumentParser(prog="python -m recall.run_bab4_recall")
    p.add_argument("--only", default=None, help="mis. W1,W2 (bawaan: semua)")
    p.add_argument("--skip-rerun", action="store_true",
                   help="W3 tidak melatih ulang; pakai hasil W3 yang sudah ada di folder keluaran")
    p.add_argument("--folds", default=None, help="fold W3, mis. 0 atau 0,1 (bawaan: semua)")
    return p.parse_args(argv)


def write_readme(res: dict) -> None:
    out = IO.OUT
    w3 = res.get("W3", {})
    lines = ["# Recall Bab 4: Opsi C v3 (outputs/bab4_recall)", "",
             "Analisis post-hoc atas hasil eksperimen yang sudah ada "
             "(PRD_Bab4_Recall_OpsiC_v3.md). SVD dan NMF tidak dilatih ulang; satu-satunya pelatihan "
             "adalah prediktor BaselineOnly (W3).", "",
             "## Cara menjalankan ulang", "",
             "1. Notebook `OpsiC_v3_Demographic_SVD_NMF.ipynb`: biarkan `RECALL_BAB4 = True` dan "
             "`RECALL_ONLY = True` di sel persiapan, lalu Run All. Notebook berhenti sesudah bagian "
             "recall sehingga `experiment.run_stage` dan penulisan JSON utama tidak dijalankan. "
             "`RECALL_RERUN_BASELINE = False` setara `--skip-rerun`.",
             "2. Terminal (dari folder `OpsiC-v3`): `python -m recall.run_bab4_recall` (lengkap, "
             "sekitar 1 menit) atau `python -m recall.run_bab4_recall --skip-rerun` (tanpa pelatihan; "
             "berkas identik kecuali waktu di manifest).",
             "3. Uji satu fold W3: `python -m recall.run_bab4_recall --only W3 --folds 0`.", "",
             "## Status", "",
             f"- W1 (a) vs analysis.aggregate: {res.get('W1', {}).get('check', 'tidak dijalankan')}",
             f"- W2 F1-DeltaDP: {res.get('W2', {}).get('line', 'tidak dijalankan')}",
             f"- W3 pemeriksaan kewarasan: **{w3.get('status', 'tidak dijalankan')}**"
             + (f" ({w3.get('n_pass')}/{w3.get('n_checks')} lulus, maks |selisih| "
                f"{w3.get('max_abs_diff', float('nan')):.1e})" if "n_checks" in w3 else ""),
             f"- W4: {res.get('W4', {}).get('line', 'tidak dijalankan')}",
             f"- W5 tidak cocok dengan draft: {res.get('W5', {}).get('line', 'tidak dijalankan')}",
             f"- Berkas terlindungi tidak berubah: **{res.get('protected_unchanged')}** "
             f"({res.get('n_protected')} berkas diperiksa)", "",
             "## Indeks berkas", "", "| Berkas | Isi |", "|---|---|"]
    for rel, desc in FILE_DESC.items():
        mark = "" if (out / rel).exists() else " (BELUM DIBUAT)"
        lines.append(f"| `{rel}`{mark} | {desc} |")
    for f in range(len(C.SEEDS)):
        rel = f"03_baseline_rerun/baseline_full_fold{f}.json"
        mark = "" if (out / rel).exists() else " (BELUM DIBUAT)"
        lines.append(f"| `{rel}`{mark} | W3: titik metrik baseline fold {f} (tanpa array bootstrap) |")
    for name in EXPECTED_FIGS:
        for ext in ("png", "pdf"):
            rel = f"04_kombinasi/figures/{name}.{ext}"
            mark = "" if (out / rel).exists() else " (BELUM DIBUAT)"
            lines.append(f"| `{rel}`{mark} | W4: gambar ({'PNG 300 dpi' if ext == 'png' else 'PDF vektor'}) |")
    lines += ["", "## Masalah dan catatan", ""]
    if IO.ISSUES:
        lines += [f"- **{i['work']}**: {i['message']}" for i in IO.ISSUES]
    else:
        lines.append("- Tidak ada masalah yang menghentikan butir mana pun.")
    lines += [
        "- Interpreter: `.venv` di root proyek tidak berisi numpy/pandas/surprise (hanya pip), "
        "sehingga recall dijalankan dengan interpreter yang dipakai kernel notebook (lihat "
        "`manifest.json` > environment.python_executable). Opsi `python -I` tidak dipakai karena "
        "memutus site-packages pengguna (dateutil); sebagai gantinya `recall/io_utils.py` menaruh "
        "root proyek di sys.path[0] dan memastikan `src` terbaca dari `OpsiC-v3/src`.",
        "- P@10 BaselineOnly sama dengan P@10 tanpa ambang pada kedua jalur: regularisasi b_i "
        "menyusutkan bias film yang jarang dirating, sehingga 10 film teratas sudah memiliki >= 20 rating.",
        "- Grafik ringkasan (K_ringkasan_*) dan W_warm_vs_baseline_alpha0 memuat metrik berbeda per panel, "
        "sehingga sumbu y tidak disamakan antar panel; sumbu MAE tidak dimulai dari nol (tertulis di "
        "legenda dan caption). Pada K_mae/K_p10/K_dp sumbu y satu baris memakai skala yang sama.",
        "- Butir W5 tambahan (X-4.1, X-4.2, X-4.3, X-4.4, X-4.11, X-4.14, W2-DP) memverifikasi angka "
        "Lampiran A lain yang tidak berlabel CEK.",
        "- Perbandingan model - baseline di W4 bersifat deskriptif (bukan keluarga uji Bab 3): tanpa "
        "Holm dan tanpa tingkat bukti.", ""]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")


def write_manifest(res: dict, before: dict, after: dict) -> None:
    files = sorted(p for p in IO.OUT.rglob("*") if p.is_file() and p.name != "manifest.json")
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    man = {"generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "prd": "PRD_Bab4_Recall_OpsiC_v3.md",
           "main_json": {"path": "outputs/hasil_running_opsiC_v3.json", "sha256": IO.main_json_sha()},
           "k_selected": IO.k_selected(), "quick_mode": C.QUICK_MODE,
           "environment": IO.environment(),
           "args": res.get("args"),
           "w3_status": res.get("W3", {}).get("status"),
           "protected": {"paths": [p.relative_to(IO.ROOT).as_posix() for p in IO.PROTECTED],
                         "n_files": len(after), "unchanged": not changed, "changed_files": changed,
                         "sha256_before": before, "sha256_after_equal_before": not changed},
           "files": [{"path": p.relative_to(IO.OUT).as_posix(), "bytes": p.stat().st_size,
                      "sha256": IO.sha256(p)} for p in files],
           "issues": IO.ISSUES}
    IO.write_json(IO.OUT / "manifest.json", man)


def main(argv=None) -> dict:
    args = parse(argv)
    if C.QUICK_MODE:
        raise RuntimeError("QUICK_MODE harus False (PRD batasan 4); jangan panggil apply_quick_mode")
    only = ALL if not args.only else [x.strip().upper() for x in args.only.split(",")]
    folds = None if not args.folds else [int(x) for x in args.folds.split(",")]
    IO.reset_state()
    IO.ensure_dirs()
    t0 = time.perf_counter()
    IO.log(f"recall Bab 4 | only={only} skip_rerun={args.skip_rerun} folds={folds}")
    before = IO.tree_hashes()
    res = {"args": {"only": only, "skip_rerun": args.skip_rerun, "folds": folds}}

    if "W3" in only:
        from recall import w3_baseline_rerun as W3
        res["W3"] = W3.status_from_disk() if args.skip_rerun else W3.run(folds)
    elif "W4" in only or "W5" in only:
        from recall import w3_baseline_rerun as W3
        res["W3"] = W3.status_from_disk()
    w1 = None
    if "W1" in only:
        from recall import w1_pergroup as W1
        w1 = W1.run()
        cs = w1["check_summary"]
        res["W1"] = {"check": f"{cs['n_checks'] - max(cs['n_fail'], 0)}/{cs['n_checks']} lulus "
                              f"(maks selisih {cs['max_abs_diff']:.1e}, kriteria <= 1e-9)"}
    if "W2" in only:
        from recall import w2_dp_test as W2
        w2 = W2.run()
        s = w2["summary"]
        res["W2"] = {"summary": s,
                     "line": f"{s['n_significant']}/6 signifikan setelah Holm; SVD lebih timpang "
                             f"{s['svd_more_unequal'] or '-'}; NMF lebih timpang {s['nmf_more_unequal'] or '-'}"}
    if "W4" in only:
        from recall import w4_kombinasi as W4
        r4 = W4.run()
        res["W4"] = {"n_figures": r4["n_figures"], "baseline_source": r4["baseline_source"],
                     "patterns": W4.key_patterns(r4["summary"], IO.k_selected()),
                     "line": f"{r4['n_figures']} berkas gambar; baseline dari {r4['baseline_source']}"}
    if "W5" in only:
        from recall import w5_verifikasi as W5
        if w1 is None and not (IO.DIRS["W1"] / "pergroup.json").exists():
            from recall import w1_pergroup as W1
            w1 = W1.run()
        r5 = W5.run(w1)
        res["W5"] = {"not_matching": r5["not_matching"], "summary": r5["summary"],
                     "line": ", ".join(f"{x['id']} ({x['status']})" for x in r5["not_matching"]) or "tidak ada"}

    after = IO.tree_hashes()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    res["protected_unchanged"] = not changed
    res["n_protected"] = len(after)
    if changed:
        IO.issue("BATASAN", f"berkas terlindungi berubah selama recall: {changed[:10]}")
    IO.log(f"berkas terlindungi tidak berubah: {not changed} ({len(after)} berkas)")
    write_readme(res)
    IO.flush_log()
    write_manifest(res, before, after)
    print_summary(res, time.perf_counter() - t0)
    return res


def print_summary(res: dict, sec: float) -> None:
    p = IO.log
    p("")
    p("=" * 78)
    p("RINGKASAN UNTUK PALIH")
    p("=" * 78)
    w3 = res.get("W3", {})
    p(f"1. W3 pemeriksaan kewarasan: {w3.get('status', 'tidak dijalankan')}"
      + (f" ({w3['n_pass']}/{w3['n_checks']} lulus)" if "n_checks" in w3 else ""))
    p(f"2. F1-DeltaDP: {res.get('W2', {}).get('line', 'tidak dijalankan')}")
    p("3. Pola utama grafik kombinasi (deskriptif):")
    for x in res.get("W4", {}).get("patterns", ["W4 tidak dijalankan"]):
        p(f"   - {x}")
    p("4. Butir W5 yang tidak cocok dengan draft:")
    nm = res.get("W5", {}).get("not_matching")
    if nm is None:
        p("   - W5 tidak dijalankan")
    elif not nm:
        p("   - tidak ada")
    for x in nm or []:
        p(f"   - {x['id']}: {x['status']}; " + "; ".join(
            f"{c['label']}: JSON {c['json']:.5f} vs draft {c['draft']}" for c in x["checks"]
            if isinstance(c["json"], (int, float))))
    p(f"Berkas terlindungi tidak berubah: {res.get('protected_unchanged')} | keluaran: {IO.OUT}")
    p(f"(selesai dalam {sec:.0f} detik)")


if __name__ == "__main__":
    main()
