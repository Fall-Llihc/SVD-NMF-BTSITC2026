# Recall Bab 4: Opsi C v3 (outputs/bab4_recall)

Analisis post-hoc atas hasil eksperimen yang sudah ada (PRD_Bab4_Recall_OpsiC_v3.md). SVD dan NMF tidak dilatih ulang; satu-satunya pelatihan adalah prediktor BaselineOnly (W3).

## Cara menjalankan ulang

1. Notebook `OpsiC_v3_Demographic_SVD_NMF.ipynb`: biarkan `RECALL_BAB4 = True` dan `RECALL_ONLY = True` di sel persiapan, lalu Run All. Notebook berhenti sesudah bagian recall sehingga `experiment.run_stage` dan penulisan JSON utama tidak dijalankan. `RECALL_RERUN_BASELINE = False` setara `--skip-rerun`.
2. Terminal (dari folder `OpsiC-v3`): `python -m recall.run_bab4_recall` (lengkap, sekitar 1 menit) atau `python -m recall.run_bab4_recall --skip-rerun` (tanpa pelatihan; berkas identik kecuali waktu di manifest).
3. Uji satu fold W3: `python -m recall.run_bab4_recall --only W3 --folds 0`.

## Status

- W1 (a) vs analysis.aggregate: 228/228 lulus (maks selisih 0.0e+00, kriteria <= 1e-9)
- W2 F1-DeltaDP: 2/6 signifikan setelah Holm; SVD lebih timpang ['warm|dp_g', 'cold|dp_u']; NMF lebih timpang -
- W3 pemeriksaan kewarasan: **LULUS** (190/190 lulus, maks |selisih| 0.0e+00)
- W4: 18 berkas gambar; baseline dari W3 rerun (lulus pemeriksaan kewarasan)
- W5 tidak cocok dengan draft: tidak ada
- Berkas terlindungi tidak berubah: **True** (765 berkas diperiksa)

## Indeks berkas

| Berkas | Isi |
|---|---|
| `README.md` | indeks berkas, cara menjalankan ulang, daftar masalah |
| `manifest.json` | daftar berkas + sha256, waktu, versi pustaka, sha256 JSON utama, cek berkas terlindungi |
| `01_pergroup/pergroup.json` | W1: MAE per kelompok (per fold, rata-rata, SD) dan kesenjangan cara (a) dan (b) |
| `01_pergroup/pergroup_warm.csv` | W1: format panjang, jalur pengguna lama (termasuk BaselineOnly) |
| `01_pergroup/pergroup_cold.csv` | W1: format panjang, jalur pengguna baru, semua kategori input |
| `02_dp_test/dp_test.json` | W2: keluarga F1-DeltaDP (6 uji, Nadeau-Bengio + Holm) |
| `02_dp_test/dp_test.csv` | W2: ringkasan tabel F1-DeltaDP |
| `03_baseline_rerun/baseline_full_summary.csv` | W3: rata-rata dan SD baseline per jalur (MAE, RMSE, gap, DP, P@10) |
| `03_baseline_rerun/baseline_rerun_check.csv` | W3: pemeriksaan kewarasan rerun vs cache_v3.3 (toleransi 1e-6) |
| `04_kombinasi/tables/kombinasi_long.csv` | W4: satu baris per (encoding, kombinasi, kategori, model, alpha, fold) + baseline |
| `04_kombinasi/tables/kombinasi_summary.csv` | W4: rata-rata dan SD per kategori dan per rata-rata tingkat |
| `04_kombinasi/tables/kombinasi_vs_baseline.csv` | W4: selisih model - baseline per fold, IK 95% NB (deskriptif) |
| `04_kombinasi/tables/warm_vs_baseline_alpha0.csv` | W4: pengguna lama alpha = 0 vs baseline |
| `04_kombinasi/captions.md` | W4: draf caption + pola yang terbaca |
| `05_verifikasi_bab4/verifikasi_bab4.md` | W5: verifikasi butir CEK (untuk dibaca) |
| `05_verifikasi_bab4/verifikasi_bab4.json` | W5: verifikasi butir CEK (terstruktur) |
| `logs/run.log` | log jalannya recall (tanpa cap waktu agar dapat dibandingkan) |
| `03_baseline_rerun/baseline_full_fold0.json` | W3: titik metrik baseline fold 0 (tanpa array bootstrap) |
| `03_baseline_rerun/baseline_full_fold1.json` | W3: titik metrik baseline fold 1 (tanpa array bootstrap) |
| `03_baseline_rerun/baseline_full_fold2.json` | W3: titik metrik baseline fold 2 (tanpa array bootstrap) |
| `03_baseline_rerun/baseline_full_fold3.json` | W3: titik metrik baseline fold 3 (tanpa array bootstrap) |
| `03_baseline_rerun/baseline_full_fold4.json` | W3: titik metrik baseline fold 4 (tanpa array bootstrap) |
| `04_kombinasi/figures/K_mae_full.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_mae_full.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_p10_full.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_p10_full.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_dp_full.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_dp_full.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_ringkasan_alpha1_full.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_ringkasan_alpha1_full.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_ringkasan_alpha8_full.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_ringkasan_alpha8_full.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_mae_member5.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_mae_member5.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_p10_member5.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_p10_member5.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/K_dp_member5.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/K_dp_member5.pdf` | W4: gambar (PDF vektor) |
| `04_kombinasi/figures/W_warm_vs_baseline_alpha0.png` | W4: gambar (PNG 300 dpi) |
| `04_kombinasi/figures/W_warm_vs_baseline_alpha0.pdf` | W4: gambar (PDF vektor) |

## Masalah dan catatan

- Tidak ada masalah yang menghentikan butir mana pun.
- Interpreter: `.venv` di root proyek tidak berisi numpy/pandas/surprise (hanya pip), sehingga recall dijalankan dengan interpreter yang dipakai kernel notebook (lihat `manifest.json` > environment.python_executable). Opsi `python -I` tidak dipakai karena memutus site-packages pengguna (dateutil); sebagai gantinya `recall/io_utils.py` menaruh root proyek di sys.path[0] dan memastikan `src` terbaca dari `OpsiC-v3/src`.
- P@10 BaselineOnly sama dengan P@10 tanpa ambang pada kedua jalur: regularisasi b_i menyusutkan bias film yang jarang dirating, sehingga 10 film teratas sudah memiliki >= 20 rating.
- Grafik ringkasan (K_ringkasan_*) dan W_warm_vs_baseline_alpha0 memuat metrik berbeda per panel, sehingga sumbu y tidak disamakan antar panel; sumbu MAE tidak dimulai dari nol (tertulis di legenda dan caption). Pada K_mae/K_p10/K_dp sumbu y satu baris memakai skala yang sama.
- Butir W5 tambahan (X-4.1, X-4.2, X-4.3, X-4.4, X-4.11, X-4.14, W2-DP) memverifikasi angka Lampiran A lain yang tidak berlabel CEK.
- Perbandingan model - baseline di W4 bersifat deskriptif (bukan keluarga uji Bab 3): tanpa Holm dan tanpa tingkat bukti.
