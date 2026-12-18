"""
run_revisi.py
=============
Titik masuk revisi camera-ready BTS-I2C 2026.

Contoh (dari root OpsiC-v3, dengan .venv proyek):
    .venv\\Scripts\\python.exe -m revisi_camready.run_revisi --only R1 R2 R3 R4 R5
    .venv\\Scripts\\python.exe -m revisi_camready.run_revisi --only T1 T2 T3
    .venv\\Scripts\\python.exe -m revisi_camready.run_revisi --only T4          (opsional, lama)
    set REVISI_QUICK=1 & .venv\\Scripts\\python.exe -m revisi_camready.run_revisi --only T1 T2 T3
        (uji alur cepat: keluaran ke *_quick, TIDAK untuk dilaporkan)
Dari notebook: from revisi_camready.run_revisi import main; main(["--only", "R1", ...]).

Keluaran: outputs/revisi_camready/ (README.md, manifest.json, logs/) dan
outputs/cache_revisi/ (sel SVDnb). Berkas terlindungi (src/, cache_v3.3/, JSON utama,
bab4_recall/, figures/, tables_skripsi/) diperiksa sebelum dan sesudah.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone

from revisi_camready import common as CM

ORDER = ["R1", "R2", "R3", "R4", "R5", "T1", "T2", "T3", "T4"]
DEFAULT = ["R1", "R2", "R3", "R4", "R5", "T1", "T2", "T3"]


def _job(name):
    if name == "R1":
        from revisi_camready import r1_matched_k as M; return M.run
    if name == "R2":
        from revisi_camready import r2_fold0 as M; return M.run
    if name == "R3":
        from revisi_camready import r3_tuning as M; return M.run
    if name == "R4":
        from revisi_camready import r4_weight_matched as M; return M.run
    if name == "R5":
        from revisi_camready import r5_raw_values as M; return M.run
    if name == "T1":
        from revisi_camready import t_tuning as M; return M.run_t1
    if name == "T2":
        from revisi_camready import t2_cells_svdnb as M; return M.run
    if name == "T3":
        from revisi_camready import t3_infer_svdnb as M; return M.run
    if name == "T4":
        from revisi_camready import t_tuning as M; return M.run_t4
    raise ValueError(name)


def _summary_line(name, res) -> str:
    try:
        if name == "R1":
            d = res["decision_rule"]
            ok = all(v["cocok_4_desimal"] for v in res["families"]["R1-anchor"]["check_vs_paper"].values())
            return f"anchor cocok paper: {ok}; {d['consequence']}"
        if name == "R2":
            return (f"fold 0 bersih: {res['split_check']['fold0_clean_existing_user_path']}; "
                    f"fold 0 di luar PI95 fold 1-4: {res['fold0_outside_pi95'] or 'tidak ada'}")
        if name == "R3":
            return "; ".join(f"{m}: terbaik-kedua {v['best_minus_second']:.5f}"
                             for m, v in res["selected"].items())
        if name == "R4":
            return res["decision_rule"]
        if name == "R5":
            return (f"{res['n_checks']} butir, tidak cocok {res['n_mismatch']}, "
                    f"tidak tersedia {res['n_not_available']}")
        if name == "T1":
            return f"hp terbaik SVDnb {res['best']}"
        if name == "T2":
            return f"dihitung {res['computed']}, dari cache {res['from_cache']}"
        if name == "T3":
            return f"gap tingkat A: {res['gap_grade_A'] or 'tidak ada'}"
        if name == "T4":
            return json.dumps(res["interpretation"], ensure_ascii=False)
    except Exception as e:  # ringkasan tidak boleh menggagalkan running
        return f"(ringkasan gagal: {e})"
    return ""


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=ORDER, default=DEFAULT)
    args = ap.parse_args(argv)
    jobs = [j for j in ORDER if j in args.only]
    CM.OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    CM.log(f"revisi camera-ready | jobs={jobs} | quick={CM.QUICK} | {datetime.now(timezone.utc).isoformat()}")
    before = CM.snapshot_protected()
    results, status, skip = {}, {}, set()
    for j in jobs:
        if j in skip:
            status[j] = {"ok": False, "seconds": 0.0, "error": "dilewati karena T-1/T-2 gagal"}
            continue
        tj = time.time()
        try:
            results[j] = _job(j)()
            status[j] = {"ok": True, "seconds": time.time() - tj,
                         "summary": _summary_line(j, results[j])}
        except Exception as e:
            import traceback
            CM.issue(j, f"{type(e).__name__}: {e}")
            CM.log(traceback.format_exc())
            status[j] = {"ok": False, "seconds": time.time() - tj, "error": f"{type(e).__name__}: {e}"}
            if j in ("T1", "T2"):   # T-3 bergantung pada T-1 dan T-2
                CM.log("  T-1/T-2 gagal: T-3 dilewati")
                skip.add("T3")
    after = CM.snapshot_protected()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if changed:
        CM.issue("guard", f"berkas terlindungi berubah: {changed[:20]}")
    outputs = {str(p.relative_to(CM.ROOT)): CM.sha256(p) for p in sorted(CM.OUT.rglob("*"))
               if p.is_file() and p.suffix in (".json", ".csv") and p.name != "manifest.json"}
    manifest_p = CM.OUT / "manifest.json"
    old = json.load(open(manifest_p, encoding="utf-8")) if manifest_p.exists() else {"runs": []}
    run = {"utc": datetime.now(timezone.utc).isoformat(), "jobs": list(status), "status": status,
           "issues": list(CM.ISSUES), "protected_unchanged": not changed,
           "n_protected_files": len(after), "environment": CM.environment(),
           "seconds_total": time.time() - t0}
    old["runs"].append(run)
    old["outputs_sha256"] = outputs
    CM.write_json("manifest.json", old)
    _write_readme(old)
    CM.log("\n" + "=" * 78 + "\nRINGKASAN REVISI CAMERA-READY\n" + "=" * 78)
    for j, s in status.items():
        CM.log(f"{j}: {'OK' if s['ok'] else 'GAGAL'} ({s['seconds']:.0f} dtk) | "
               f"{s.get('summary') or s.get('error')}")
    CM.log(f"masalah tercatat: {len(CM.ISSUES)} | berkas terlindungi tidak berubah: {not changed}")
    CM.log(f"keluaran: {CM.OUT}")
    CM.flush_log()
    return {"status": status, "results": results, "issues": list(CM.ISSUES)}


def _write_readme(manifest: dict) -> None:
    last = manifest["runs"][-1]
    lines = ["# Keluaran revisi camera-ready BTS-I2C 2026", "",
             "Dibuat otomatis oleh `revisi_camready/run_revisi.py`. Rincian di `manifest.json`.", "",
             "| Folder | Isi | Pelatihan |", "|---|---|---|",
             "| R1/ | SVD vs NMF pada k yang sama, anchor reproduksi IV.A | tidak |",
             "| R2/ | Sensitivitas fold 0 (fold bersih) dan cek split tuning | tidak |",
             "| R3/ | Kelandaian optimum tuning | tidak |",
             "| R4/ | Pencocokan jumlah pseudo-rating full vs member5 | tidak |",
             "| R5/ | Nilai mentah dan verifikasi angka paper | tidak |",
             "| T1/ | Tuning SVD tanpa bias (fold 0) | ya, 27 fit |",
             "| T2/ | Sel SVD tanpa bias alpha = 0 (ke outputs/cache_revisi/) | ya, 10 sel |",
             "| T3/ | Inferensi SVD tanpa bias | tidak |",
             "| T4/ | (opsional) tuning per fold 1-4 | ya, 144 fit |", "",
             f"## Running terakhir ({last['utc']})", ""]
    for j, s in last["status"].items():
        lines.append(f"- **{j}**: {'OK' if s['ok'] else 'GAGAL'} ({s['seconds']:.0f} dtk). "
                     f"{s.get('summary') or s.get('error')}")
    lines += ["", f"Berkas terlindungi tidak berubah: **{last['protected_unchanged']}**", "",
              "## Masalah", ""]
    lines += [f"- [{i['work']}] {i['message']}" for i in last["issues"]] or ["- tidak ada"]
    (CM.OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
