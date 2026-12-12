# PRD: Recall Hasil Opsi C v3 untuk Bab 4 (pergroup, uji ΔDP, baseline lengkap, grafik kombinasi 1/2/3)

**Pemilik:** Arkhan Falih Fahrie Puspita (Palih)
**Pelaksana:** Claude Code (VS Code), di folder proyek `OpsiC-v3`
**Tanggal:** 9 Desember 2026
**Status:** siap dikerjakan

---

## 0. Ringkasan untuk pelaksana

Kerjakan analisis *post-hoc* dari hasil eksperimen yang sudah ada. **Jangan melatih ulang SVD maupun NMF.** Satu-satunya model yang boleh dilatih ulang adalah prediktor `BaselineOnly` (Surprise). Model ini murah (sekitar 5 menit untuk 5 *fold*) dan dibutuhkan karena *cache*-nya tidak menyimpan prediksi, sehingga DP dan P@10 *baseline* belum pernah dihitung.

Semua keluaran masuk ke **satu folder**: `outputs/bab4_recall/`.

Ada lima pekerjaan:

| ID | Pekerjaan | Butuh pelatihan? |
|---|---|---|
| W1 | `pergroup.json`: MAE per kelompok demografis, kedua jalur | Tidak (JSON utama + *cache baseline*) |
| W2 | `dp_test.json`: uji F1-ΔDP (SVD vs NMF, α = 0) dengan Nadeau-Bengio + Holm | Tidak (JSON utama) |
| W3 | *Baseline* lengkap: MAE, RMSE, DP, P@10 per *fold* | **Ya, BaselineOnly saja** |
| W4 | Grafik dan tabel **perbandingan SVD dan NMF terhadap *baseline* untuk kombinasi 1, 2, dan 3 atribut** (permintaan dosen pembimbing) | Tidak (JSON utama + hasil W3) |
| W5 | Laporan verifikasi angka Bab 4 (butir CEK) | Tidak |

W4 adalah prioritas utama karena diminta langsung oleh dosen pembimbing.

---

## 1. Konteks proyek

- Penelitian: bias demografis SVD (*biased*, k = 20) dan NMF (non-*biased*, k = 200) pada MovieLens 1M, dengan validasi 5-*fold*, dua jalur (pengguna lama `warm`, pengguna baru `cold`), dan *pseudo-item* demografis berbobot α ∈ {0, 1, 2, 4, 8}.
- Hasil eksperimen lengkap (700 sel) sudah ada di:
  - `outputs/hasil_running_opsiC_v3.json` (24 MB, protokol v3.4)
  - `outputs/cache_v3.3/*.pkl` (sel per *fold*, termasuk `baseline__s{0..4}.pkl`)
- Kode sumber ada di `src/`. Fungsi yang **wajib dipakai ulang** (jangan ditulis ulang dengan logika sendiri):
  - `src/evaluation.py`: `SeedContext`, `baseline_cell`, `_per_user`, `accuracy_block`, `dp_block`, `precision_block`
  - `src/models.py`: `eligible_items`, `topn_from_scores`, `movie_items`, `seen_lists`
  - `src/features.py`: `build_trainset`
  - `src/analysis.py`: `_nadeau_bengio` (uji t terkoreksi, faktor 1/5 + 1/4, df = 4, Holm)
  - `src/stats_tools.py`: `holm`
  - `src/config.py`: semua konstanta (`DP_THRESHOLD = 4.0`, `AGE_REFERENCE = "25-34"`, `OCC_UNCLASSIFIED`, `POP_MIN_RATINGS = 20`, `LIKE_THRESHOLD = 4.0`, `TOP_N_SMALL = 10`, `SCENARIOS`, `SEEDS`)
- `seed` pada JSON berarti **indeks *fold*** (0 sampai 4).
- k terpilih ada di `analysis.k_selected` = `{"SVD": 20, "NMF": 200}`. Selalu ambil dari JSON, jangan *hardcode*.

---

## 2. Batasan (wajib dipatuhi)

1. **Jangan mengubah** isi `src/`, `outputs/cache_v3.3/`, `outputs/hasil_running_opsiC_v3.json`, `outputs/figures/`, `outputs/tables_skripsi/`, maupun notebook. Semua kode baru ditulis di folder baru `recall/`.
2. **Jangan menjalankan** notebook atau `experiment.run_stage` dengan STAGE apa pun, termasuk `"baseline"` dan `"analysis"`. `run_baselines` akan melewati *fold* yang sudah ada di *cache*, dan `STAGE="analysis"` akan menimpa JSON utama. Keduanya tidak boleh dipakai.
3. **Jangan menyimpan** hasil *rerun baseline* ke `outputs/cache_v3.3/`. Simpan hanya ke `outputs/bab4_recall/03_baseline_rerun/`.
4. `QUICK_MODE` harus `False`. Jangan memanggil `config.apply_quick_mode`.
5. Jalankan dengan *environment* proyek (`.venv` di root `OpsiC-v3`, Python yang sama dengan yang menghasilkan *cache*). Catat versi Python, numpy, pandas, scipy, scikit-surprise, dan matplotlib di `manifest.json`.
6. Bila suatu nilai tidak bisa dihitung atau tidak cocok dengan pemeriksaan kewarasan, **berhenti pada butir itu**, tulis alasannya di `README.md` folder keluaran, lalu lanjutkan butir lain. Jangan mengarang atau menambal angka.
7. Gunakan `python -I` atau `sys.path` eksplisit agar `src` yang dipakai adalah `OpsiC-v3/src`, bukan `kaggle_run-py-v3/`.

---

## 3. Struktur kode baru

```
OpsiC-v3/
└── recall/
    ├── __init__.py
    ├── io_utils.py          muat JSON utama, muat cache baseline, tulis JSON/CSV, hash sha256
    ├── w1_pergroup.py
    ├── w2_dp_test.py
    ├── w3_baseline_rerun.py
    ├── w4_kombinasi.py      tabel + grafik kombinasi 1/2/3 dan jalur lama vs baseline
    ├── w5_verifikasi.py
    ├── style.py             gaya matplotlib (pakai ulang plots_skripsi.setup_matplotlib_style bila cocok)
    └── run_bab4_recall.py   entry point: python -m recall.run_bab4_recall [--only W1,W2,...] [--skip-rerun]
```

`--skip-rerun` berarti W3 tidak melatih ulang, tetapi memakai hasil W3 yang sudah ada di folder keluaran. Bila hasil itu belum ada, W4 menggambar *baseline* hanya untuk MAE dan menandai DP serta P@10 *baseline* sebagai tidak tersedia.

---

## 4. Struktur folder keluaran

```
outputs/bab4_recall/
├── README.md                      indeks seluruh berkas, cara menjalankan ulang, daftar masalah
├── manifest.json                  daftar berkas + sha256, waktu, versi pustaka, sha256 JSON utama
├── 01_pergroup/
│   ├── pergroup.json
│   ├── pergroup_warm.csv
│   └── pergroup_cold.csv
├── 02_dp_test/
│   ├── dp_test.json
│   └── dp_test.csv
├── 03_baseline_rerun/
│   ├── baseline_full_fold{0..4}.json
│   ├── baseline_full_summary.csv
│   └── baseline_rerun_check.csv
├── 04_kombinasi/
│   ├── figures/
│   │   ├── K_mae_full.png / .pdf
│   │   ├── K_p10_full.png / .pdf
│   │   ├── K_dp_full.png / .pdf
│   │   ├── K_ringkasan_alpha1_full.png / .pdf
│   │   ├── K_ringkasan_alpha8_full.png / .pdf
│   │   ├── K_mae_member5.png / .pdf          (sekunder)
│   │   ├── K_p10_member5.png / .pdf          (sekunder)
│   │   ├── K_dp_member5.png / .pdf           (sekunder)
│   │   └── W_warm_vs_baseline_alpha0.png / .pdf
│   ├── tables/
│   │   ├── kombinasi_long.csv
│   │   ├── kombinasi_summary.csv
│   │   ├── kombinasi_vs_baseline.csv
│   │   └── warm_vs_baseline_alpha0.csv
│   └── captions.md
├── 05_verifikasi_bab4/
│   ├── verifikasi_bab4.md
│   └── verifikasi_bab4.json
└── logs/
    └── run.log
```

---

## 5. Definisi metrik (harus sama dengan `src`)

| Simbol | Kolom JSON | Definisi |
|---|---|---|
| MAE | `mae` | rata-rata galat absolut per jalur |
| ΔG | `gap_gender` | \|MAE_F − MAE_M\| |
| ΔA | `gap_age_ref` | maks atas kelompok usia selain acuan dari (MAE_usia − MAE_25–34) |
| ΔO | `gap_occ` | maks − min MAE atas 4 kelompok pekerjaan, **tanpa** "Tidak terklasifikasi" |
| DP gender/usia/pekerjaan | `dp_g`, `dp_u`, `dp_o` | maks − min proporsi prediksi ≥ 4,0 per kelompok, dihitung atas baris rating uji |
| P@10 | `p10` | presisi Top-10 dengan ambang popularitas ≥ 20 rating (metrik utama) |
| P@10 tanpa ambang | `p10_nothr` | pelengkap |

Kategori input pengguna baru (`scenario` pada jalur `cold`):

| Kombinasi | Jumlah atribut | `scenario` |
|---|---|---|
| — | 0 | `default` (hanya ada pada α = 0) |
| **Kombinasi 1** | 1 | `gender`, `age`, `occ` |
| **Kombinasi 2** | 2 | `gender_age`, `gender_occ`, `age_occ` |
| **Kombinasi 3** | 3 | `gender_age_occ` |

Pada α = 0, semua kategori identik dengan `default` karena tidak ada *pseudo-item*. Di grafik, titik α = 0 untuk setiap kategori memakai baris `default`.

---

## 6. Spesifikasi pekerjaan

### W1. `pergroup.json`

**Sumber:** `analysis.table`. Filter: `encoding == "full"`, `variant == "-"`, `k == k_selected[model]`, semua α, kedua jalur. Untuk `cold`, ambil semua `scenario`. *Baseline* diambil dari `cache_v3.3/baseline__s{f}.pkl` (`[path]["point"]`), lalu dibandingkan dengan hasil W3.

**Kolom per kelompok:** `mae_g_F`, `mae_g_M`, tujuh `mae_u_*`, lima `mae_o_*`.

**Skema `pergroup.json`:**

```json
{
  "source": {"json_sha256": "...", "k_selected": {"SVD": 20, "NMF": 200}},
  "definitions": {"gap_gender": "...", "gap_age_ref": "...", "gap_occ": "..."},
  "records": [
    {"path": "warm", "scenario": "-", "model": "SVD", "k": 20, "alpha": 0, "encoding": "full",
     "groups": {"gender": {"F": {"per_fold": [..5..], "mean": 0.0, "sd": 0.0}, "M": {...}},
                "age_group": {"Under 18": {...}, "...": {...}},
                "occ_group": {"Keahlian tinggi": {...}, "...": {...}}},
     "gaps": {"gap_gender": {"mean_of_fold_gaps": 0.0, "gap_of_mean_groups": 0.0, "per_fold": [..]},
              "gap_age_ref": {...}, "gap_occ": {...}}}
  ],
  "baseline": [{"path": "warm", "...": "struktur sama, model = BaselineOnly"}]
}
```

**Wajib:** setiap kesenjangan dihitung **dua cara**:
- (a) `mean_of_fold_gaps`: hitung kesenjangan per *fold*, lalu dirata-rata. Ini definisi `analysis.aggregate`.
- (b) `gap_of_mean_groups`: rata-ratakan MAE per kelompok antar *fold*, lalu hitung kesenjangannya. Ini yang terjadi bila pembaca menghitung dari Tabel 4.3.

Perbedaan keduanya menjelaskan butir R-04 (lihat Lampiran A).

**CSV:** format panjang, satu baris per (jalur, kategori, model, α, *fold*, atribut, kelompok, MAE).

**Kriteria lulus:** nilai (a) sama dengan `analysis.aggregate` hingga 1e-9 untuk ΔG, ΔA, ΔO.

### W2. `dp_test.json`

**Pertanyaan:** pada α = 0 dan k terpilih, apakah ΔDP SVD berbeda dari ΔDP NMF? Ini keluarga F1-ΔDP: 3 atribut × 2 jalur = 6 uji.

**Langkah:**
1. Untuk setiap jalur (`warm` dengan `scenario == "-"`, `cold` dengan `scenario == "default"`), atribut (`dp_g`, `dp_u`, `dp_o`), dan *fold* f, hitung d_f = DP_SVD,f − DP_NMF,f.
2. Bentuk `per_seed = {f: {nama_uji: {"mean": d_f}}}`, lalu panggil `src.analysis._nadeau_bengio(per_seed, names)`. Jangan menulis ulang rumusnya.
3. CI 95% NB: rata-rata(d) ± t(0,975; 4) × sqrt((1/5 + 1/4) × var(d, ddof=1)).
4. Holm atas 6 uji (fungsi itu sudah memanggil `S.holm`).

**Skema:**

```json
{
  "family": "F1-DeltaDP", "n_tests": 6, "alpha_config": 0, "k_selected": {"SVD": 20, "NMF": 200},
  "method": "Nadeau-Bengio corrected t-test atas 5 nilai per fold, faktor 1/5+1/4, df=4, Holm per keluarga",
  "tests": {
    "warm|dp_g": {"svd": {"per_fold": [..], "mean": 0, "sd": 0}, "nmf": {...},
                  "diff_per_fold": [..], "mean_diff": 0, "ci95_nb": [0, 0], "t": 0,
                  "p": 0, "p_holm": 0, "significant_holm": false,
                  "direction": "SVD lebih timpang | NMF lebih timpang | -",
                  "n_folds_same_sign": 0}
  },
  "summary": {"n_significant": 0, "svd_more_unequal": [], "nmf_more_unequal": []}
}
```

Kemudian bandingkan dengan Tabel 4.1 baris F1-ΔDP dan Tabel 4.5 di draft Bab 4. Tulis kecocokannya di W5.

### W3. *Rerun* BaselineOnly lengkap (satu-satunya pelatihan)

**Tujuan:** melengkapi DP dan P@10 *baseline* untuk kedua jalur, ditambah RMSE bila belum ada di *cache*.

**Langkah per *fold* f ∈ {0, …, 4}:**
1. Muat data seperti notebook (`src.data`) dan bangun `ctx = evaluation.SeedContext(ratings, users, movies, f)`, persis seperti `experiment.run_baselines`.
2. Buat fungsi baru `baseline_cell_full(ctx)` di `recall/w3_baseline_rerun.py`. Salin logika `evaluation.baseline_cell` apa adanya, lalu **tambahkan**:
   - **Warm:** `dp_block(est, te, ctx.users)`. Untuk P@10, susun matriks skor μ + b_u + b_i untuk `ctx.warm_units` atas seluruh item film. Ambil Top-10 dengan `MD.topn_from_scores(S, MD.eligible_items(ts, tr), C.TOP_N_SMALL, seen)` (film yang sudah ditonton dikecualikan seperti `warm_cell`). Lalu `precision_block(raw_items[top10], ctx.warm_units, ctx.rel_warm, ctx.wlab)`. Hitung juga `p10_nothr` dengan `MD.movie_items(ts)`.
   - **Cold:** `dp_block(est2, cr, ctx.users)`. Untuk P@10, skor μ + b_i sama untuk semua pengguna baru, sehingga hanya ada satu daftar Top-10. Pakai `eligible_items(ts2, wr)` dan `precision_block(..., ctx.cold_units, ctx.rel_cold, ctx.clab)`, lalu `p10_nothr`.
   - RMSE: ambil dari `accuracy_block` bila sudah ada di `point`. Bila belum, hitung dari `se` dan `n`.
3. Simpan per *fold* ke `03_baseline_rerun/baseline_full_fold{f}.json`. Simpan hanya `point` dan skalar, tanpa array *bootstrap*.

**Pemeriksaan kewarasan (wajib, menentukan apakah W3 boleh dipakai):** bandingkan dengan `cache_v3.3/baseline__s{f}.pkl` untuk `mae`, `gap_gender`, `gap_age_ref`, `gap_occ`, dan semua `mae_g_*`, `mae_u_*`, `mae_o_*`, pada kedua jalur. Toleransinya |selisih| ≤ 1e-6. Tulis hasilnya ke `baseline_rerun_check.csv` dengan kolom `fold, path, metric, cache, rerun, abs_diff, pass`.
- Bila ada yang gagal: **jangan pakai** DP dan P@10 hasil *rerun*. Tulis "W3 GAGAL REPRODUKSI" di README dan teruskan W4 dengan *baseline* MAE dari *cache* saja.

**`baseline_full_summary.csv`:** rata-rata dan SD antar *fold* untuk `mae`, `rmse`, `gap_*`, `dp_g`, `dp_u`, `dp_o`, `p10`, `p10_nothr`, per jalur.

### W4. Grafik dan tabel kombinasi 1, 2, 3 terhadap *baseline* (prioritas utama)

**Permintaan pembimbing:** grafik perbandingan performa SVD dan NMF terhadap *baseline* untuk kombinasi 1, 2, dan 3 atribut input. Metrik yang diminta: **MAE, DP, dan P@10**.

**Data:**
- **Model:** `analysis.table`, jalur `cold`, k terpilih, `encoding ∈ {"full", "member5"}` (*full* utama, *member5* sekunder), α ∈ {0, 1, 2, 4, 8}, semua *fold*. Titik α = 0 memakai `scenario == "default"`, dan untuk *member5* tetap memakai `default` dengan `encoding == "full"` karena pada α = 0 tidak ada *pseudo-item*. Tandai ini di caption.
- ***Baseline*:** hasil W3 jalur `cold` (μ + b_i, sama untuk semua kategori karena tanpa demografi).
- **Agregasi per kombinasi:** untuk setiap *fold*, rata-ratakan dulu kategori dalam satu tingkat kombinasi. Sesudah itu hitung rata-rata dan SD antar *fold*. Dengan cara ini SD tetap mencerminkan variasi antar *fold*.

**Tabel:**
- `kombinasi_long.csv`: `encoding, kombinasi, scenario, model, alpha, fold, mae, dp_g, dp_u, dp_o, p10, p10_nothr`, ditambah baris `model = BaselineOnly` (α kosong).
- `kombinasi_summary.csv`: rata-rata dan SD per (`encoding, kombinasi, scenario|"rata-rata tingkat", model, alpha, metrik`).
- `kombinasi_vs_baseline.csv`: selisih model − *baseline* per *fold*, lalu rata-rata, SD, dan CI 95% NB (faktor 1/5 + 1/4, df = 4). Beri label kolom `status = "deskriptif"`. Uji ini **bukan** keluarga Bab 3, jadi jangan diberi Holm atau tingkat bukti A/B/C.

**Grafik (semua dengan gaya yang sama):**

| Berkas | Tata letak | Isi |
|---|---|---|
| `K_mae_full` | 1 × 3 panel: Kombinasi 1, 2, 3 | Sumbu x: α (0, 1, 2, 4, 8, jarak sama). Sumbu y: MAE. Garis SVD (biru) dan NMF (oranye) untuk tiap kategori dalam panel; bedakan kategori dengan gaya garis dan penanda. Pita ±1 SD antar *fold*. Garis horizontal putus-putus abu-abu = BaselineOnly (pita ±1 SD tipis). |
| `K_p10_full` | 1 × 3 | Sama, metrik P@10 (`p10`). |
| `K_dp_full` | 3 × 3: baris DP gender, usia, pekerjaan; kolom Kombinasi 1, 2, 3 | Sama, metrik `dp_g`, `dp_u`, `dp_o`. |
| `K_ringkasan_alpha1_full`, `K_ringkasan_alpha8_full` | 1 × 3 panel: MAE, P@10, DP gender | Batang berkelompok: sumbu x Kombinasi 1, 2, 3; dua batang SVD dan NMF (rata-rata tingkat, galat ±1 SD); garis horizontal BaselineOnly; garis titik-titik *Default* α = 0 per model. Ini grafik ringkas untuk bimbingan. |
| `K_*_member5` | sama dengan versi *full* | Pengodean *member5*, sekunder (lampiran). |
| `W_warm_vs_baseline_alpha0` | 1 × 3 panel: MAE, DP (g/u/o berdampingan), P@10 | Jalur pengguna lama, α = 0, k terpilih: batang BaselineOnly, SVD, NMF dengan galat ±1 SD. Mendukung Tabel 4.2 dan 4.6. |

**Aturan gaya:**
- Label dan legenda berbahasa Indonesia: "Kombinasi 1 (satu atribut)", "Gender", "Usia", "Pekerjaan", "Gender + Usia", dan seterusnya, "Prediktor *baseline*", "*Default* (α = 0)".
- Desimal memakai koma (pakai `FuncFormatter`).
- Tanpa judul di dalam gambar, karena caption ditulis di naskah.
- Sumbu y panel dalam satu baris memakai skala yang sama.
- Lebar 16 cm. Simpan PNG 300 dpi dan PDF vektor.
- Warna SVD dan NMF sama dengan `plots_skripsi.py`. Bila tidak ada, pakai biru `#1f6fb2` dan oranye `#b8661a`; *baseline* abu-abu `#6b6b6b`.
- Sertakan keterangan kecil "k SVD = 20, k NMF = 200; rata-rata 5 *fold*, pita ±1 SD" di legenda atau di `captions.md`, bukan sebagai judul.

**`captions.md`:** satu draf caption per gambar dalam bahasa Indonesia formal, tanpa kata ganti orang dan tanpa em dash. Format: "**Gambar 4.x** <isi>". Untuk tiap gambar tambahkan dua sampai tiga butir "Pola yang terbaca" dengan angka dari `kombinasi_summary.csv`, misalnya pada α berapa model melampaui *baseline*. Butir itu hanya deskripsi angka, bukan klaim signifikansi.

### W5. Verifikasi angka Bab 4 (butir CEK)

Tulis `verifikasi_bab4.md` (untuk dibaca manusia) dan `verifikasi_bab4.json` (terstruktur). Untuk setiap butir: **nilai dari JSON, lokasi kunci JSON, nilai di draft (Lampiran A), status cocok/tidak, dan penjelasan bila tidak cocok.**

| ID | Yang diperiksa | Lokasi di JSON utama |
|---|---|---|
| T-01 | Tabel 4.6: kolom *Baseline*, SVD, NMF, selisih, CI, dan tingkat. Jelaskan mengapa "selisih" tidak sama dengan "kolom model − kolom *baseline*" (Lampiran B) | `analysis.confound.decisions`, `confound.baseline_points`, `confound.per_seed`, `pooled.confound`, `inference_summary.tests["F8"]` |
| T-04 | Semua uji F2 bertingkat A atau C, dan semua uji F8-relatif bertingkat A atau C: nama uji, nilai, arah, CI, tingkat | `inference_summary.tests["F2"]`, `["F8-relatif"]`, `inference_summary.evidence_tiers` |
| T-06 | Enam baris F1: `p_holm` (gabungan dan NB), arah, jumlah *fold* signifikan. Juga uji asal "p = 0,14" untuk selisih MAE pengguna lama SVD − NMF di Tabel 4.2 | `inference_summary.tests["F1"]`, `h1.decisions`, `h1.per_seed`, `pooled.h1` |
| T-11 | F8-relatif untuk ΔA dan ΔO, kedua model, kedua jalur | `inference_summary.tests["F8-relatif"]`, `confound.relative` |
| T-16 | Definisi operasional "kesesuaian tanda pada kedalaman data sama" (84%) dan "pada k sama" (14%), serta n = 100 | `evt_robustness.summary`, `evt_robustness.per_config`, fungsi `analysis.evt_robustness` |
| R-03 | Proporsi *Moment* negatif 98,5% (F) dan 100% (M): rentang k yang dipakai (`EVT_K_LO`, `EVT_K_HI` = 1–5%), jumlah sel (330), dan apakah konsisten dengan Tabel 4.17 (Moment M +0,029 pada rentang 5–20%) | `evt_agreement`, `analysis` sekitar baris 820–835, `evt_sensitivity` |
| T-15 | Asal MDE asimtotik 0,91 dan MDE *bootstrap* 0,11: konfigurasi dan rumusnya | `evt_precision.results` (`mde_asym`, `mde_boot`), `analysis` sekitar baris 860–889 |
| N-05 | Arti "sel" pada Tabel 4.18 (konfigurasi model × α × gender × *fold*?) | `evt_robustness.per_config`, `evt_agreement.n_cells` |
| T-23 | A(α) *member-only* per α (1, 2, 4, 8) untuk SVD dan NMF, *member5* dan *membermean*, beserta α = 0 | `analysis.aggregate` (`amp_gender`, jalur warm, `encoding` member5/membermean) |
| N-02 | Semua uji F3b-ablasi (64): nama, metrik (MAE, ΔG, ΔA, ΔO), nilai, tingkat. Tandai 11 hasil B dan hasil A | `inference_summary.tests["F3b-ablation"]`, `new_user_profile.ablation` |
| R-04 | ΔO SVD pengguna lama: 0,0334 (aggregate) vs 0,0331 (dihitung dari Tabel 4.3). Buktikan dengan W1 (a) vs (b) | `aggregate`, hasil W1 |
| T-27 | Alasan RMSE dan P@10 *baseline* sebelumnya tidak tersedia, dan nilainya sekarang dari W3 | `evaluation.baseline_cell`, hasil W3 |
| T-22 (opsional) | Pasangan bobot sebanding: *full* α = 1 vs *member5* α = 4; *full* α = 2 vs *member5* α = 8. Laporkan `w_*` (bobot relatif) dan MAE/kesenjangan | `analysis.table` kolom `w_*` |
| T-14 (opsional) | Jumlah rating tiap judul Top-10 pada Tabel 4.13 | `analysis.rankings` + `data/ml-1m/ratings.dat` |

Untuk tiap uji, tampilkan juga `tier` dan `status` (`robust`/gabungan saja/per *fold* saja) apa adanya dari JSON. Jangan menurunkan ulang tingkat bukti dengan aturan sendiri.

---

## 7. Urutan kerja yang disarankan

1. Baca `README.md` proyek, `src/config.py`, `src/evaluation.py` (bagian `baseline_cell`, `warm_cell`, `cold_cell`), dan `src/analysis.py` (`_nadeau_bengio`, `evt_robustness`).
2. Tulis `recall/io_utils.py`, lalu cetak ringkasan JSON utama untuk memastikan kunci-kuncinya.
3. W1, lalu W2 (cepat, tanpa pelatihan).
4. W3: jalankan dulu satu *fold* (`--only W3 --folds 0`), cek `baseline_rerun_check.csv`, baru jalankan lima *fold*.
5. W4, lalu periksa setiap PNG dengan membukanya.
6. W5.
7. Tulis `README.md` dan `manifest.json` folder keluaran.

---

## 8. Kriteria selesai

- [ ] Folder `outputs/bab4_recall/` berisi semua berkas pada Bagian 4, atau README menjelaskan berkas yang tidak dibuat beserta alasannya.
- [ ] Tidak ada berkas di `src/`, `outputs/cache_v3.3/`, `outputs/hasil_running_opsiC_v3.json`, `outputs/figures/`, dan `outputs/tables_skripsi/` yang berubah. Cek dengan sha256 sebelum dan sesudah, lalu catat di `manifest.json`.
- [ ] W1: nilai (a) sama dengan `analysis.aggregate` (≤ 1e-9).
- [ ] W3: `baseline_rerun_check.csv` semua `pass = True`, atau README menyatakan gagal reproduksi.
- [ ] W4: sembilan gambar inti (*full*: 3 metrik + 2 ringkasan; *member5*: 3; *warm*: 1) dalam PNG dan PDF, dengan desimal koma dan label Indonesia.
- [ ] W5: setiap ID di tabel W5 punya status `cocok`, `tidak cocok` (dengan nilai benar), atau `tidak ditemukan` (dengan kunci yang sudah dicari).
- [ ] `python -m recall.run_bab4_recall --skip-rerun` dapat dijalankan ulang dan menghasilkan berkas yang identik, kecuali waktu di manifest.

---

## 9. Yang dikirim balik ke Palih

Setelah selesai, Claude Code menampilkan ringkasan di terminal:
1. Hasil pemeriksaan W3 (lulus atau gagal).
2. Ringkasan F1-ΔDP: berapa uji yang signifikan setelah Holm dan ke arah mana.
3. Tiga pola utama dari grafik kombinasi (deskriptif).
4. Daftar ID W5 yang **tidak cocok** dengan draft.

Folder `outputs/bab4_recall/` kemudian diunggah ke sesi Claude untuk menutup penanda CEK di Bab 4.

---

## Lampiran A. Angka di draft Bab 4 yang harus dicocokkan (W5)

**Tabel 4.2** (α = 0)

| Model | MAE lama | RMSE lama | P@10 lama | MAE baru (*Default*) | RMSE baru | P@10 baru |
|---|---|---|---|---|---|---|
| SVD (k = 20) | 0,6700 | 0,8541 | 0,0713 | 0,7908 | 0,9824 | 0,2061 |
| NMF (k = 200) | 0,6706 | 0,8472 | 0,1042 | 0,8102 | 0,9960 | 0,2394 |
| *Baseline* | 0,7193 | – | – | 0,7803 | – | – |
| SVD − NMF [IK 95% NB] | −0,0006 [−0,0015; 0,0003] | +0,0069 [0,0061; 0,0077] | −0,0329 [−0,0341; −0,0317] | −0,0194 [−0,0251; −0,0136] | −0,0135 [−0,0196; −0,0074] | −0,0333 [−0,0484; −0,0182] |

Teks menyebut p = 0,14 untuk selisih MAE pengguna lama (asal uji belum jelas).

**Tabel 4.3** (MAE per kelompok, pengguna lama, α = 0; SVD / NMF)
Perempuan 0,6963 / 0,6971 · Laki-laki 0,6614 / 0,6619 · < 18 0,7335 / 0,7384 · 18–24 0,6950 / 0,6959 · 25–34 0,6685 / 0,6686 · 35–44 0,6573 / 0,6578 · 45–49 0,6537 / 0,6543 · 50–55 0,6527 / 0,6540 · 56+ 0,6550 / 0,6549 · Keahlian tinggi 0,6651 / 0,6655 · Keahlian menengah 0,6665 / 0,6672 · Pelajar/mahasiswa 0,6982 / 0,6998 · Tidak bekerja 0,6801 / 0,6835 · Tidak terklasifikasi 0,6597 / 0,6590

**Tabel 4.4** (F1, α = 0; SVD / NMF / selisih [IK NB] / δ / tingkat)
- Lama ΔG 0,0349 / 0,0352 / −0,0002 [−0,0024; 0,0019] / 0,0035 / –
- Lama ΔA 0,0650 / 0,0698 / −0,0048 [−0,0112; 0,0016] / 0,0065 / –
- Lama ΔO 0,0334 / 0,0343 / −0,0009 [−0,0048; 0,0030] / 0,0033 / –
- Baru ΔG 0,0210 / 0,0262 / −0,0052 [−0,0161; 0,0056] / 0,0021 / B (NMF lebih besar)
- Baru ΔA 0,1119 / 0,1222 / −0,0104 [−0,0238; 0,0030] / 0,0112 / –
- Baru ΔO 0,0763 / 0,0784 / −0,0021 [−0,0165; 0,0123] / 0,0076 / –

**Tabel 4.6** (*Baseline* / SVD / NMF / SVD − *baseline* [IK] tingkat / NMF − *baseline* [IK] tingkat)
- Lama ΔG 0,0283 / 0,0349 / 0,0352 / +0,0066 [0,0033; 0,0099] A / +0,0068 [0,0041; 0,0096] A
- Lama ΔA 0,0954 / 0,0650 / 0,0698 / −0,0304 [−0,0343; −0,0266] A (kokoh) / −0,0257 [−0,0320; −0,0194] A
- Lama ΔO 0,0487 / 0,0334 / 0,0343 / −0,0147 [−0,0207; −0,0086] A / −0,0138 [−0,0171; −0,0105] C
- Baru ΔG 0,0197 / 0,0210 / 0,0262 / +0,0011 [−0,0068; 0,0089] – / +0,0055 [−0,0130; 0,0241] –
- Baru ΔA 0,1057 / 0,1119 / 0,1222 / +0,0055 [−0,0093; 0,0203] – / +0,0156 [−0,0117; 0,0428] –
- Baru ΔO 0,0709 / 0,0763 / 0,0784 / +0,0017 [−0,0141; 0,0175] – / +0,0020 [−0,0273; 0,0312] –

**Angka lain di teks:**
- Tabel 4.1: F2 punya 4 hasil A dan 1 hasil C; F8-relatif punya 3 hasil A dan 3 hasil C; F4 8 dari 8 naik pada ≥ 4 dari 5 *fold*; F3b-ablasi punya 11 hasil B.
- 4.2.3, A(α) *member-only*: "SVD −0,0038 hingga −0,0053; NMF +0,0005 hingga +0,0014". NMF *membermean* α = 8 tertulis +0,0004. A(α) *full* SVD: +0,0502 [0,0385; 0,0620] pada α = 1 dan +0,0655 [0,0554; 0,0756] pada α = 8. NMF: +0,0765 [0,0693; 0,0836] pada α = 1 dan +0,1068 [0,0955; 0,1181] pada α = 8.
- 4.2.7 / Tabel 4.18: kesesuaian tanda 84% (kedalaman sama) dan 14% (k sama); *Moment* negatif 98,5% (F) dan 100% (M); MDE asimtotik 0,91 dan *bootstrap* 0,11.
- Tabel 4.11, *baseline* jalur baru: MAE 0,7803; ΔG 0,0197; ΔA 0,1057; ΔO 0,0709.
- Tabel 4.14, *probe*: 0,220 [0,217; 0,224] SVD dan 0,239 [0,232; 0,246] NMF pada α = 0; input gender + usia α = 1 → 8: 0,298 → 0,337 (SVD) dan 0,319 → 0,330 (NMF); pembanding 0,351.

## Lampiran B. Petunjuk diagnostik T-01 (dari pemeriksaan awal)

Dari `analysis.aggregate` (rata-rata kesenjangan per *fold*), SVD warm ΔO = 0,0334 dan *baseline* warm ΔO = 0,0487 (`confound.baseline_points`), sehingga selisih kolomnya −0,0153. Sementara itu `confound.decisions["SVD|warm|gap_occ"].mean_diff.mean` = −0,01467, yang cocok dengan −0,0147 di draft. Karena rata-rata selisih per *fold* seharusnya sama dengan selisih rata-rata bila *fold*-nya sama, perbedaan ini kemungkinan berasal dari salah satu sebab berikut:
- (i) `confound` membandingkan *baseline* dengan sel yang berbeda dari `aggregate` (misalnya metrik `sub_*`, *fold* yang dibuang karena divergen, atau baris lain);
- (ii) kolom selisih di draft diambil dari inferensi gabungan (`pooled.confound`), sedangkan kolom nilai diambil dari `aggregate`.

Telusuri kode `analysis.py` untuk keluarga F8 dan `pooled.py`, lalu laporkan sumber yang tepat untuk setiap kolom Tabel 4.6. Rekomendasikan satu sumber yang konsisten, yaitu nilai dan selisih dari estimasi yang sama.
