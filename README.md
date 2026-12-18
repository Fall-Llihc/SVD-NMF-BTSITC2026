# Analisis Bias Demografis pada SVD dan NMF dalam Sistem Rekomendasi

Kode dan bukti eksperimen untuk Tugas Akhir **"Analisis Bias Demografis pada SVD dan NMF dalam Sistem Rekomendasi Menggunakan Pendekatan *Extreme Value Theory*"** (Program Studi Sarjana Sains Data, Fakultas Informatika, Universitas Telkom, 2026). Repositori yang sama juga dipakai untuk paper BTS-I2C 2026.

> **Versi yang dirujuk Buku TA:** *tag* [`buku-ta-v1`](https://github.com/Fall-Llihc/SVD-NMF-BTSITC2026/tree/buku-ta-v1). Cabang `main` bisa berubah sesudah tanggal itu.

> **Version cited by the BTS-I2C 2026 camera-ready paper:** tag [`bts-i2c-2026`](https://github.com/Fall-Llihc/SVD-NMF-BTSITC2026/tree/bts-i2c-2026). See the English section below.

---

## BTS-I2C 2026 paper: additional checks (English)

This repository also holds the code and outputs of the paper *"Effects of Demographic Encoding and Algorithm Choice on Demographic Bias in SVD and NMF Recommender Systems"* (2026 3rd BTS-I2C, EDAS paper 1571382622). The camera-ready version adds checks requested in the review. Their code is in `revisi_camready/` and their outputs are in `outputs/revisi_camready/` and `outputs/cache_revisi/`. The thesis version under tag `buku-ta-v1` is not changed by these additions.

| Paper | Check | Code | Outputs |
|---|---|---|---|
| Sec. III-B, Table I (row "SVD, no bias") | SVD without bias terms (`biased=False`), tuned at k = 20 on the fold 0 validation split with the SVD grid | `revisi_camready/t_tuning.py` (T1) | `outputs/revisi_camready/T1/` |
| Table I (row "SVD, no bias"), Sec. IV-A | Cells at α = 0 for both user paths and 5 folds; inference against NMF and biased SVD | `revisi_camready/t2_cells_svdnb.py` (T2), `revisi_camready/t3_infer_svdnb.py` (T3) | `outputs/cache_revisi/` (10 cells), `outputs/revisi_camready/T3/` |
| Table I (rows "SVD k=200", "NMF k=20"), Sec. IV-A | SVD vs. NMF at the same number of factors (k = 20 and k = 200) | `revisi_camready/r1_matched_k.py` (R1) | `outputs/revisi_camready/R1/` |
| Sec. III-C | Tuning repeated on the training part of folds 1 to 4 at the selected k | `revisi_camready/t_tuning.py` (T4) | `outputs/revisi_camready/T4/` |
| Sec. IV-C | Full vs. member5 encoding at matched numbers of pseudo-ratings | `revisi_camready/r4_weight_matched.py` (R4) | `outputs/revisi_camready/R4/` |
| Tables I-II, Sec. IV-A | Recomputation of printed numbers (rounding corrections) | `revisi_camready/r5_raw_values.py` (R5) | `outputs/revisi_camready/R5/` |
| Not reported in the paper | Fold 0 sensitivity, flatness of the tuning optimum | `r2_fold0.py` (R2), `r3_tuning.py` (R3) | `outputs/revisi_camready/R2/`, `R3/` |

Inference follows the paper: pooled user-level bootstrap with the same weights as `src/pooled.py` (B = 9999), Nadeau-Bengio corrected t-test over the 5 fold estimates, and Holm correction per family. Differences in the paper text are means over the five folds; Table I gives pooled estimates.

Run from the repository root with MovieLens 1M in `data/ml-1m/`:

```bash
python -m revisi_camready.run_revisi --only R1 R2 R3 R4 R5   # recall only, no training
python -m revisi_camready.run_revisi --only T1 T2 T3         # SVD without bias terms
python -m revisi_camready.run_revisi --only T4               # tuning within folds 1-4 (long)
```

R1 to R5 only read `outputs/cache_v3.3/`. T1, T2, and T4 train new models. Cells of SVD without bias terms are written to `outputs/cache_revisi/`, never to `outputs/cache_v3.3/`, because the cache file name does not encode the bias setting. Every run appends its status, environment, and a check of protected files to `outputs/revisi_camready/manifest.json`.

Environment of the revision runs (16 Dec 2026, from `manifest.json`): Windows 11, Python 3.14.7, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-surprise 1.1.5. Run times: R1 to R5 26 s, T1 870 s, T2 470 s, T3 3 s, T4 15,267 s. The main experiment (700 cells) used Python 3.11.18, as described under *Persiapan* below. Console logs of the revision runs are not included because they contain local paths.

---

## Ringkasan

Penelitian ini membandingkan **Singular Value Decomposition (SVD)** dan **Non-negative Matrix Factorization (NMF)** pada MovieLens 1M. Fokusnya adalah kesenjangan galat dan kesenjangan rekomendasi antarkelompok gender, usia, dan pekerjaan. Atribut demografis dimasukkan sebagai *pseudo-item* dengan dua skema pengodean:
- pengodean kontras (*full*);
- *member-only encoding* (*member5*, *membermean*).

Evaluasi memakai validasi silang 5-*fold* pada dua jalur:
- **pengguna lama**: pengguna yang sudah memiliki riwayat rating di data latih;
- **pengguna baru**: pengguna yang diprediksi lewat *fold-in*.

Buku TA menyusun hasil dalam tiga skenario:
1. SVD dan NMF tanpa masukan demografis (α = 0; Hipotesis Pertama);
2. SVD dan NMF dengan masukan demografis (α > 0, skema pengodean, atribut tunggal dan gabungan, representasi laten);
3. *trade-off* akurasi dan keadilan serta indeks ekor (*front* Pareto, korelasi Spearman parsial, *Pickands Estimator*; Hipotesis Kedua).

Prediktor *baseline* (`BaselineOnly`) tetap dijalankan per *fold* (W3) dan hasilnya tersimpan di repositori, tetapi tidak dibahas di buku sejak revisi 14 Des 2026 (Lampiran B buku, deviasi 3 dan 19).

| Komponen | Isi |
|---|---|
| Model | SVD (Surprise, `biased=True`, *k* terpilih 20) dan NMF (tanpa bias, *k* terpilih 200), grid *k* ∈ {10, 20, 50, 100, 200} |
| Bobot demografis | α ∈ {0, 1, 2, 4, 8} |
| Metrik akurasi | MAE, RMSE, *Precision*@10 |
| Metrik keadilan | Kesenjangan MAE ΔG, ΔA, ΔO; *Demographic Parity* (ΔDP, ambang rating 4); amplifikasi genre A(α) |
| *Extreme Value Theory* | *Pickands Estimator* dan *Moment Estimator* pada eksposur Top-100 |
| Inferensi | *Paired bootstrap* (B = 9.999), uji *t* terkoreksi Nadeau-Bengio, koreksi Holm, noninferioritas, *front* Pareto, korelasi Spearman parsial |
| Ekuivalensi | Seluruh IK 95% Nadeau-Bengio selisih berada di dalam ±δ (setara dengan dua uji satu sisi/TOST pada taraf 2,5% per sisi); aturan diterapkan pada keluaran W5 |

**Hasil utama** (rata-rata per *fold*, rincian di Bab 4 buku):
- Tanpa masukan demografis, kesenjangan galat SVD dan NMF tidak berbeda signifikan. Kesenjangan gender pengguna lama ekuivalen: selisih SVD dikurangi NMF −0,0002, IK 95% Nadeau-Bengio [−0,0024; 0,0019], berada di dalam batas ±0,0035 (δ = 10% dari ΔG terkecil kedua model, 0,0349). Sumber: `recall/w5_verifikasi.py` (fungsi `x44`) dan `outputs/bab4_recall/05_verifikasi_bab4/`.
- SVD lebih timpang pada ΔDP gender pengguna lama (+0,0057, p<sub>Holm</sub> = 0,014) dan ΔDP usia pengguna baru (+0,0403, p<sub>Holm</sub> = 0,002). Keduanya temuan sekunder.
- Korelasi akurasi dan kesenjangan tidak signifikan setelah koreksi Holm (p<sub>Holm</sub> terkecil 0,144).
- Kedua hipotesis penelitian tidak didukung.
- *Pickands Estimator* tidak stabil terhadap pilihan ambang, sehingga hanya dilaporkan sebagai diagnostik.

---

## Struktur repositori

```
.
├── OpsiC_v3_Demographic_SVD_NMF.ipynb   # Notebook utama: penalaan, 700 sel eksperimen, analisis (variabel STAGE)
├── src/                                 # Modul eksperimen (versi protokol v3.4)
│   ├── config.py                        # Seluruh parameter: grid k, α, fold, ambang, jumlah bootstrap
│   ├── data.py, features.py             # Pemuatan MovieLens 1M, pembagian fold, pseudo-item demografis
│   ├── models.py, tuning.py             # SVD, NMF, BaselineOnly, penalaan k
│   ├── experiment.py, evaluation.py     # Eksekusi sel, MAE/RMSE/P@10, kesenjangan, ΔDP, amplifikasi
│   ├── evt.py                           # Pickands dan Moment Estimator
│   ├── latent.py                        # Analisis representasi laten dan linear probe
│   ├── stats_tools.py, analysis.py      # Bootstrap, Nadeau-Bengio, Holm, noninferioritas, Pareto, putusan
│   ├── pooled.py, recorder.py, report.py, utils.py, eda.py
│   └── plots.py, plots_skripsi.py       # Grafik
├── recall/                              # Analisis pasca-eksperimen untuk Bab 4 (tanpa pelatihan SVD/NMF)
│   ├── run_bab4_recall.py               # Menjalankan W1–W5
│   ├── w1_pergroup.py                   # W1: MAE per kelompok demografis
│   ├── w2_dp_test.py                    # W2: uji selisih ΔDP SVD dan NMF (deviasi 32)
│   ├── w3_baseline_rerun.py             # W3: BaselineOnly per fold untuk kedua jalur
│   ├── w4_kombinasi.py                  # W4: atribut tunggal dan gabungan pengguna baru
│   ├── w5_verifikasi.py                 # W5: verifikasi angka Bab 4 terhadap JSON
│   ├── w6_h2_test.py                    # W6: uji Hipotesis Kedua per fold (deviasi 33)
│   ├── w7_gambar_revisi.py              # W7: Gambar 4.2–4.7 (opsi --tanpa-baseline untuk versi buku)
│   ├── w8_gambar_id.py                  # W8: Gambar 4.1 dan 4.8 berlabel Indonesia
│   └── __init__.py, io_utils.py, style.py
├── outputs/
│   ├── hasil_running_opsiC_v3.json                  # JSON utama (4 Nov 2026, Python 3.11.18)
│   ├── hasil_running_opsiC_v3_analisis_10des.json   # Analisis ulang dari sel yang sama (10 Des 2026)
│   ├── cache_v3.3/                                  # Cache prediksi per sel
│   ├── figures/                                     # Grafik 01–13 keluaran notebook
│   └── bab4_recall/                                 # Keluaran W1–W8, manifest.json, logs/, README.md
├── kaggle_run-py-v3/                    # Salinan kode untuk eksekusi di Kaggle (tidak dipakai buku)
├── PRD_Bab4_Recall_OpsiC_v3.md          # Spesifikasi analisis recall
├── SETUP_LOKAL.md, SETUP_KAGGLE.md      # Panduan lingkungan
├── environment.yml, requirements.txt, requirements_freeze.txt
└── RELEASE_NOTES.md
```

---

## Persiapan

### Lingkungan

Hasil di buku diperoleh dengan Python 3.11.18, NumPy 2.4.6, pandas 3.1.0, SciPy 1.17.1, scikit-learn 1.9.1, scikit-surprise 1.1.5, dan matplotlib 3.11.2 (tercatat di `environment` pada JSON utama). Eksperimen dijalankan pada satu PC (Windows 11, Intel Core i7-13700, RAM 32 GB) secara sekuensial.

Lingkungan yang setara dengan buku:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install numpy==2.4.6 pandas==3.1.0 scipy==1.17.1 scikit-learn==1.9.1 scikit-surprise==1.1.5 matplotlib==3.11.2 jupyter nbconvert
```

Alternatif:
- `pip install -r requirements.txt` (versi tidak dikunci, kecuali scikit-surprise 1.1.5);
- `conda env create -f environment.yml` (Python 3.11, rincian di `SETUP_LOKAL.md`);
- `pip install -r requirements_freeze.txt`, yaitu lingkungan Python 3.14 yang dipakai untuk analisis ulang 10 Des dan skrip `recall/` (NumPy 2.5.5, SciPy 1.18.1).

### Data

MovieLens 1M tidak disertakan karena lisensi GroupLens.

1. Unduh dari <https://grouplens.org/datasets/movielens/1m/>.
2. Ekstrak `ratings.dat`, `users.dat`, dan `movies.dat` ke `data/ml-1m/` di akar repositori. Folder ini adalah `DATA_DIR` pada `src/config.py`. Lokasi lain dapat dipakai lewat variabel lingkungan `OPSI_DATA_DIR`.
3. Opsional: tahap `"control"` membandingkan hasilnya dengan `data/reference/baseline_v3_combined_analysis.json` bila berkas itu ada. Salinannya tersedia di `kaggle_run-py-v3/baseline_v3_combined_analysis.json`. Bila berkas tidak ada, perbandingan dilewati.

Folder `data/` diabaikan Git (`.gitignore`).

---

## Reproduksi

Jalankan semua perintah dari akar repositori.

| Tahap | Perintah | Waktu |
|---|---|---|
| 1. Penalaan, 700 sel eksperimen, dan analisis | Jalankan notebook dengan `STAGE = "all"`. Bagian analisis di akhir notebook menulis `outputs/hasil_running_opsiC_v3.json` | Sekitar 16 jam (penalaan 1,5 jam, 700 sel 14,7 jam, analisis 2,5 menit) |
| 1a. Analisis saja | Jalankan notebook dengan `STAGE = "analysis"`. Notebook memakai cache di `outputs/cache_v3.3/` tanpa pelatihan | Sekitar 2,5 menit |
| 2. Analisis Bab 4 | `python -m recall.run_bab4_recall --skip-rerun` | Beberapa menit |
| 3. Uji Hipotesis Kedua dan gambar | `python -m recall.w6_h2_test`, `python -m recall.w7_gambar_revisi --tanpa-baseline`, `python -m recall.w8_gambar_id` | Kurang dari 1 menit |

Catatan:
- Nilai `STAGE` lain (`"tuning"`, `"control"`, `"baseline"`, `"k50"`, `"k10_20"`, `"k100"`, `"k200"`, `"ablation"`, atau daftar tahap) menjalankan tahap tertentu saja. Sel yang sudah ada di cache tidak dilatih ulang.
- `QUICK_MODE = True` menjalankan grid kecil untuk menguji alur. Hasilnya tidak untuk dilaporkan.
- Tahap 2 dan 3 tidak melatih SVD atau NMF. Keduanya membaca `outputs/hasil_running_opsiC_v3.json` dan cache.
- Tahap 2 tetap membutuhkan data MovieLens di `data/ml-1m/` karena W5 membaca `ratings.dat`. Opsi `--skip-rerun` memakai hasil W3 yang sudah ada di `outputs/bab4_recall/03_baseline_rerun/`. Tanpa opsi itu, BaselineOnly dilatih ulang per *fold*.

---

## Pemetaan ke Buku TA

| Bagian buku | Isi | Sumber di repositori |
|---|---|---|
| Tabel 3.8 | *k* terpilih hasil penalaan | `outputs/hasil_running_opsiC_v3.json` (kunci `tuning`) |
| Tabel 4.1 | MAE, RMSE, P@10 pengguna lama dan baru | JSON utama; diverifikasi di `outputs/bab4_recall/05_verifikasi_bab4/` |
| Tabel 4.2 | MAE per kelompok demografis | `outputs/bab4_recall/01_pergroup/` |
| Tabel 4.3 | Selisih kesenjangan SVD dan NMF (Hipotesis Pertama, F1) | JSON utama, `analysis.h1` |
| Tabel 4.4 | ΔDP dan uji selisihnya (F1-ΔDP) | `outputs/bab4_recall/02_dp_test/dp_test.json` |
| Tabel 4.5 | Indikator representasi laten | JSON utama |
| Tabel 4.6, Gambar 4.3–4.7 | Profil lengkap terhadap *Default*; atribut tunggal dan gabungan pengguna baru | JSON utama; `outputs/bab4_recall/04_kombinasi/` (data), `09_gambar_tanpa_baseline/` (gambar) |
| Gambar 4.1 | Kesenjangan terhadap α | `outputs/bab4_recall/08_gambar_id/R_disparitas_alpha_full.png` |
| Gambar 4.2 | Perbandingan skema pengodean pengguna lama | `outputs/bab4_recall/09_gambar_tanpa_baseline/R_warm_encoding.png` |
| Tabel 4.7, Gambar 4.8 | *Front* Pareto | JSON utama, `analysis.pareto`; `08_gambar_id/R_pareto_full.png` |
| Tabel 4.8 | Korelasi parsial per *fold* (Hipotesis Kedua) | `outputs/bab4_recall/06_h2_test/h2_test.json` dan `.csv` |
| Tabel 4.9–4.10, Gambar 4.9 | Indeks ekor dan diagnostik EVT | JSON utama, `analysis.evt` dan `analysis.evt_precision` |
| Tabel 4.11 | Ringkasan uji dan putusan hipotesis | JSON utama, `analysis.h1`; `06_h2_test/h2_test.json` |
| Tidak dibahas di buku | Prediktor *baseline* per *fold* dan selisihnya terhadap SVD/NMF | `outputs/bab4_recall/03_baseline_rerun/`, `04_kombinasi/tables/*_vs_baseline*.csv`, `07_gambar_revisi/` (gambar versi lama dengan garis *baseline*) |
| Lampiran B | Deviasi protokol | JSON utama, `analysis.deviations` (31 butir) dan bagian **Deviasi** di bawah |

### Isi JSON utama

| Kunci | Isi |
|---|---|
| `config`, `environment` | Seluruh konstanta, aturan keputusan, dan versi pustaka |
| `tuning`, `control` | Hasil penalaan, *k* terpilih, kontrol reprodusibilitas |
| `dataset`, `eda`, `preprocessing` | Info data, EDA, ringkasan pembagian per *fold* |
| `analysis.table` | Satu baris per sel: jalur, kategori masukan, model, *k*, α, `seed` (indeks *fold*), skema pengodean, seluruh metrik |
| `analysis.aggregate` | Rata-rata dan SD antar-*fold* |
| `analysis.h1`, `analysis.h2` | Uji dan putusan hipotesis versi protokol |
| `analysis.pooled`, `analysis.inference_summary` | Inferensi gabungan lintas *fold* dan ringkasan putusan |
| `analysis.pareto`, `analysis.evt`, `analysis.evt_precision` | *Trade-off* dan diagnostik EVT |
| `analysis.rankings` | Top-10 per profil pengguna baru (*fold* 0, *k* terpilih) |
| `analysis.deviations` | Penyesuaian protokol saat implementasi |

---

## Dua berkas JSON

| Berkas | Tanggal | SHA-256 (awal) | Keterangan |
|---|---|---|---|
| `outputs/hasil_running_opsiC_v3.json` | 4 Nov 2026 | `d3430688…` | Keluaran asli notebook (Python 3.11.18), sesuai Tabel 3.1 buku |
| `outputs/hasil_running_opsiC_v3_analisis_10des.json` | 10 Des 2026 | `334c5e94…` | Tahap analisis dijalankan ulang dari cache sel yang sama dengan Python 3.14.7 |

Selisih kedua berkas hanya pada orde 10⁻⁸, berasal dari *bootstrap*, dan tidak mengubah satu pun putusan.

Sumber tiap keluaran `outputs/bab4_recall/`:
- W1–W5 (`01_pergroup` sampai `05_verifikasi_bab4`, `manifest.json`, `logs/run.log`) dihitung dari JSON 4 Nov. Hash `d3430688…` tercatat di `manifest.json`, `pergroup.json`, `dp_test.json`, dan `verifikasi_bab4.json`.
- W6 (`06_h2_test`) dihitung dari JSON 10 Des. Hash `334c5e94…` tercatat di `h2_test.json`.
- W7 dan W8 (`07_gambar_revisi`, `08_gambar_id`) dibuat sesudah analisis ulang 10 Des dan tidak mencatat hash.
- `09_gambar_tanpa_baseline` (W7 dengan `--tanpa-baseline`, 14 Des) dihitung dari JSON 4 Nov. Hasilnya identik piksel demi piksel dengan hasil dari JSON 10 Des.

Di repositori ini, skrip `recall/` membaca `outputs/hasil_running_opsiC_v3.json`, yaitu JSON 4 Nov.

---

## Deviasi dari protokol

Protokol v3.4 mencatat 31 deviasi di `analysis.deviations`. Dua analisis ditambahkan setelah eksperimen utama:

| No. | Analisis | Perubahan | Alasan |
|---|---|---|---|
| 32 | Uji F1-ΔDP (`recall/w2_dp_test.py`) | Selisih ΔDP SVD dan NMF pada α = 0 diuji dengan uji *t* Nadeau-Bengio dan koreksi Holm (6 uji). Hasilnya temuan sekunder dan tidak menentukan putusan Hipotesis Pertama | ΔDP direncanakan di proposal, tetapi belum diuji di protokol v3.4 |
| 33 | Uji Hipotesis Kedua per *fold* (`recall/w6_h2_test.py`) | Korelasi Spearman parsial dihitung per *fold* (25 konfigurasi *k* × α, α dikendalikan), ditransformasi Fisher-z, lalu diuji dengan Nadeau-Bengio dan koreksi Holm (6 uji) | Uji inferensial Hipotesis Kedua tanpa memperlakukan 25 konfigurasi sebagai pengamatan bebas |

---

## Sitasi

```
A. F. F. Puspita, "Analisis Bias Demografis pada SVD dan NMF dalam Sistem Rekomendasi
Menggunakan Pendekatan Extreme Value Theory," Tugas Akhir, Program Studi Sarjana Sains Data,
Fakultas Informatika, Universitas Telkom, Bandung, 2026.
```

Dataset: F. M. Harper dan J. A. Konstan, "The MovieLens Datasets: History and Context," *ACM Transactions on Interactive Intelligent Systems*, vol. 5, no. 4, 2015.
