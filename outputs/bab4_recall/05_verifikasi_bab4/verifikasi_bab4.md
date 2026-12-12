# Verifikasi angka Bab 4 (W5)

Sumber: `outputs/hasil_running_opsiC_v3.json` (sha256 `d3430688836012b4...`), hasil W1 sampai W3. Aturan cocok: selisih ≤ setengah satuan digit terakhir angka draft. Tingkat bukti dan status klaim dibaca apa adanya dari JSON.

## Ringkasan status

| ID | Butir | Status |
|---|---|---|
| T-01 | Tabel 4.6: Baseline, SVD, NMF, selisih, IK, tingkat; asal kolom selisih | **cocok** |
| T-04 | Uji F2 dan F8-relatif bertingkat A atau C | **cocok** |
| T-06 | Enam baris F1: p_holm (gabungan dan NB), arah, jumlah fold signifikan; asal p = 0,14 | **cocok (sebagian kunci tidak ditemukan)** |
| X-4.2 | Tabel 4.2 (α = 0): MAE, RMSE, P@10, Baseline, selisih SVD − NMF [IK NB] | **cocok** |
| X-4.3 | Tabel 4.3: MAE per kelompok pengguna lama, α = 0 (SVD / NMF) | **cocok** |
| X-4.4 | Tabel 4.4 (F1, α = 0): SVD, NMF, selisih [IK NB], tingkat | **cocok** |
| T-11 | F8-relatif untuk ΔA dan ΔO, kedua model, kedua jalur | **cocok** |
| T-16 | Definisi kesesuaian tanda pada kedalaman sama (84%) dan k sama (14%), n = 100 | **cocok** |
| R-03 | Proporsi Moment negatif 98,5% (F) dan 100% (M): rentang k, jumlah sel, konsistensi dengan Tabel 4.17 | **cocok** |
| T-15 | Asal MDE asimtotik 0,91 dan MDE bootstrap 0,11 | **cocok** |
| N-05 | Arti 'sel' pada Tabel 4.18 | **cocok** |
| T-23 | A(α) member-only per α dan A(α) full | **cocok** |
| N-02 | Seluruh uji F3b-ablasi (64): nama, metrik, nilai, tingkat; tanda 11 hasil B dan hasil A | **cocok** |
| R-04 | ΔO SVD pengguna lama: 0,0334 (aggregate) vs 0,0331 (dari Tabel 4.3) | **cocok** |
| T-27 | RMSE dan P@10 baseline sebelumnya tidak tersedia; nilainya dari W3 | **tidak ditemukan** |
| T-22 | (opsional) Pasangan bobot sebanding: full α = 1 vs member5 α = 4; full α = 2 vs member5 α = 8 | **cocok** |
| T-14 | (opsional) Jumlah rating setiap judul Top-10 (Tabel 4.13) | **dilaporkan** |
| X-4.1 | Tabel 4.1: F4 8 dari 8 naik pada ≥ 4 dari 5 fold | **cocok** |
| X-4.11 | Tabel 4.11: baseline jalur pengguna baru | **cocok** |
| X-4.14 | Tabel 4.14: probe pekerjaan laten | **cocok** |
| W2-DP | Tabel 4.1 baris F1-ΔDP dan Tabel 4.5 (hasil W2) | **dilaporkan** |

## T-01. Tabel 4.6: Baseline, SVD, NMF, selisih, IK, tingkat; asal kolom selisih

Status: **cocok**

Kunci JSON: `analysis.confound.baseline_points`, `analysis.aggregate`, `analysis.confound.decisions`, `analysis.confound.per_seed`, `analysis.pooled.confound.decisions`, `analysis.inference_summary.tests.F8`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| Lama ΔG Baseline | 0,0283 | 0,0283 | cocok | `confound.baseline_points['baseline|warm|gap_gender'].mean` |
| Lama ΔG kolom SVD | 0,0349 | 0,0349 | cocok | `aggregate[warm,SVD,a0].gap_gender` |
| Lama ΔG selisih SVD - baseline | 0,0066 | 0,0066 | cocok | `confound.decisions['SVD|warm|gap_gender'].mean_diff.mean` |
| Lama ΔG IK bawah SVD | 0,0033 | 0,0033 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_gender'].mean` |
| Lama ΔG IK atas SVD | 0,0099 | 0,0099 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_gender'].mean` |
| Lama ΔG tingkat SVD | A | A | cocok | `inference_summary.tests.F8['SVD|warm|gap_gender'].tingkat_bukti` |
| Lama ΔG kolom NMF | 0,0352 | 0,0352 | cocok | `aggregate[warm,NMF,a0].gap_gender` |
| Lama ΔG selisih NMF - baseline | 0,0068 | 0,0068 | cocok | `confound.decisions['NMF|warm|gap_gender'].mean_diff.mean` |
| Lama ΔG IK bawah NMF | 0,0041 | 0,0041 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_gender'].mean` |
| Lama ΔG IK atas NMF | 0,0096 | 0,0096 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_gender'].mean` |
| Lama ΔG tingkat NMF | A | A | cocok | `inference_summary.tests.F8['NMF|warm|gap_gender'].tingkat_bukti` |
| Lama ΔA Baseline | 0,0954 | 0,0954 | cocok | `confound.baseline_points['baseline|warm|gap_age_ref'].mean` |
| Lama ΔA kolom SVD | 0,0650 | 0,0650 | cocok | `aggregate[warm,SVD,a0].gap_age_ref` |
| Lama ΔA selisih SVD - baseline | −0,0304 | −0,0304 | cocok | `confound.decisions['SVD|warm|gap_age_ref'].mean_diff.mean` |
| Lama ΔA IK bawah SVD | −0,0343 | −0,0343 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_age_ref'].mean` |
| Lama ΔA IK atas SVD | −0,0266 | −0,0266 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_age_ref'].mean` |
| Lama ΔA tingkat SVD | A | A | cocok | `inference_summary.tests.F8['SVD|warm|gap_age_ref'].tingkat_bukti` |
| Lama ΔA kolom NMF | 0,0698 | 0,0698 | cocok | `aggregate[warm,NMF,a0].gap_age_ref` |
| Lama ΔA selisih NMF - baseline | −0,0257 | −0,0257 | cocok | `confound.decisions['NMF|warm|gap_age_ref'].mean_diff.mean` |
| Lama ΔA IK bawah NMF | −0,0320 | −0,0320 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_age_ref'].mean` |
| Lama ΔA IK atas NMF | −0,0194 | −0,0194 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_age_ref'].mean` |
| Lama ΔA tingkat NMF | A | A | cocok | `inference_summary.tests.F8['NMF|warm|gap_age_ref'].tingkat_bukti` |
| Lama ΔO Baseline | 0,0487 | 0,0487 | cocok | `confound.baseline_points['baseline|warm|gap_occ'].mean` |
| Lama ΔO kolom SVD | 0,0334 | 0,0334 | cocok | `aggregate[warm,SVD,a0].gap_occ` |
| Lama ΔO selisih SVD - baseline | −0,0147 | −0,0147 | cocok | `confound.decisions['SVD|warm|gap_occ'].mean_diff.mean` |
| Lama ΔO IK bawah SVD | −0,0207 | −0,0207 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_occ'].mean` |
| Lama ΔO IK atas SVD | −0,0086 | −0,0086 | cocok | `NB atas confound.per_seed[*]['SVD|warm|gap_occ'].mean` |
| Lama ΔO tingkat SVD | A | A | cocok | `inference_summary.tests.F8['SVD|warm|gap_occ'].tingkat_bukti` |
| Lama ΔO kolom NMF | 0,0343 | 0,0343 | cocok | `aggregate[warm,NMF,a0].gap_occ` |
| Lama ΔO selisih NMF - baseline | −0,0138 | −0,0138 | cocok | `confound.decisions['NMF|warm|gap_occ'].mean_diff.mean` |
| Lama ΔO IK bawah NMF | −0,0171 | −0,0171 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_occ'].mean` |
| Lama ΔO IK atas NMF | −0,0105 | −0,0105 | cocok | `NB atas confound.per_seed[*]['NMF|warm|gap_occ'].mean` |
| Lama ΔO tingkat NMF | C | C | cocok | `inference_summary.tests.F8['NMF|warm|gap_occ'].tingkat_bukti` |
| Baru ΔG Baseline | 0,0197 | 0,0197 | cocok | `confound.baseline_points['baseline|cold|gap_gender'].mean` |
| Baru ΔG kolom SVD | 0,0210 | 0,0210 | cocok | `aggregate[cold,SVD,a0].gap_gender` |
| Baru ΔG selisih SVD - baseline | 0,0011 | 0,0011 | cocok | `confound.decisions['SVD|cold|gap_gender'].mean_diff.mean` |
| Baru ΔG IK bawah SVD | −0,0068 | −0,0068 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_gender'].mean` |
| Baru ΔG IK atas SVD | 0,0089 | 0,0089 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_gender'].mean` |
| Baru ΔG tingkat SVD | - | - | cocok | `inference_summary.tests.F8['SVD|cold|gap_gender'].tingkat_bukti` |
| Baru ΔG kolom NMF | 0,0262 | 0,0262 | cocok | `aggregate[cold,NMF,a0].gap_gender` |
| Baru ΔG selisih NMF - baseline | 0,0055 | 0,0055 | cocok | `confound.decisions['NMF|cold|gap_gender'].mean_diff.mean` |
| Baru ΔG IK bawah NMF | −0,0130 | −0,0130 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_gender'].mean` |
| Baru ΔG IK atas NMF | 0,0241 | 0,0241 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_gender'].mean` |
| Baru ΔG tingkat NMF | - | - | cocok | `inference_summary.tests.F8['NMF|cold|gap_gender'].tingkat_bukti` |
| Baru ΔA Baseline | 0,1057 | 0,1057 | cocok | `confound.baseline_points['baseline|cold|gap_age_ref'].mean` |
| Baru ΔA kolom SVD | 0,1119 | 0,1119 | cocok | `aggregate[cold,SVD,a0].gap_age_ref` |
| Baru ΔA selisih SVD - baseline | 0,0055 | 0,0055 | cocok | `confound.decisions['SVD|cold|gap_age_ref'].mean_diff.mean` |
| Baru ΔA IK bawah SVD | −0,0093 | −0,0093 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_age_ref'].mean` |
| Baru ΔA IK atas SVD | 0,0203 | 0,0203 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_age_ref'].mean` |
| Baru ΔA tingkat SVD | - | - | cocok | `inference_summary.tests.F8['SVD|cold|gap_age_ref'].tingkat_bukti` |
| Baru ΔA kolom NMF | 0,1222 | 0,1222 | cocok | `aggregate[cold,NMF,a0].gap_age_ref` |
| Baru ΔA selisih NMF - baseline | 0,0156 | 0,0156 | cocok | `confound.decisions['NMF|cold|gap_age_ref'].mean_diff.mean` |
| Baru ΔA IK bawah NMF | −0,0117 | −0,0117 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_age_ref'].mean` |
| Baru ΔA IK atas NMF | 0,0428 | 0,0428 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_age_ref'].mean` |
| Baru ΔA tingkat NMF | - | - | cocok | `inference_summary.tests.F8['NMF|cold|gap_age_ref'].tingkat_bukti` |
| Baru ΔO Baseline | 0,0709 | 0,0709 | cocok | `confound.baseline_points['baseline|cold|gap_occ'].mean` |
| Baru ΔO kolom SVD | 0,0763 | 0,0763 | cocok | `aggregate[cold,SVD,a0].gap_occ` |
| Baru ΔO selisih SVD - baseline | 0,0017 | 0,0017 | cocok | `confound.decisions['SVD|cold|gap_occ'].mean_diff.mean` |
| Baru ΔO IK bawah SVD | −0,0141 | −0,0141 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_occ'].mean` |
| Baru ΔO IK atas SVD | 0,0175 | 0,0175 | cocok | `NB atas confound.per_seed[*]['SVD|cold|gap_occ'].mean` |
| Baru ΔO tingkat SVD | - | - | cocok | `inference_summary.tests.F8['SVD|cold|gap_occ'].tingkat_bukti` |
| Baru ΔO kolom NMF | 0,0784 | 0,0784 | cocok | `aggregate[cold,NMF,a0].gap_occ` |
| Baru ΔO selisih NMF - baseline | 0,0020 | 0,0020 | cocok | `confound.decisions['NMF|cold|gap_occ'].mean_diff.mean` |
| Baru ΔO IK bawah NMF | −0,0273 | −0,0273 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_occ'].mean` |
| Baru ΔO IK atas NMF | 0,0312 | 0,0312 | cocok | `NB atas confound.per_seed[*]['NMF|cold|gap_occ'].mean` |
| Baru ΔO tingkat NMF | - | - | cocok | `inference_summary.tests.F8['NMF|cold|gap_occ'].tingkat_bukti` |
| Lama ΔA SVD berstatus kokoh (robust) | robust | robust | cocok | `inference_summary.tests.F8['SVD|warm|gap_age_ref'].status` |

**sumber_kolom_tabel_4_6**

| baris | kolom_baseline | kolom_model | selisih_kolom (model - baseline) | selisih_draft (rata-rata bootstrap per fold) | IK_NB_draft | selisih_titik_per_fold (disarankan) | IK_NB_titik (disarankan) | selisih_gabungan (pooled) | tingkat_JSON | status_klaim_JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Lama ΔG SVD | 0,0283 | 0,0349 | 0,0066 | 0,0066 | [0,0033; 0,0099] | 0,0066 | [0,0033; 0,0099] | 0,0066 | A (gabungan + Nadeau-Bengio) | gabungan saja |
| Lama ΔG NMF | 0,0283 | 0,0352 | 0,0068 | 0,0068 | [0,0041; 0,0096] | 0,0068 | [0,0041; 0,0095] | 0,0068 | A (gabungan + Nadeau-Bengio) | gabungan saja |
| Lama ΔA SVD | 0,0954 | 0,0650 | −0,0304 | −0,0304 | [−0,0343; −0,0266] | −0,0304 | [−0,0339; −0,0268] | −0,0303 | A (gabungan + Nadeau-Bengio) | robust |
| Lama ΔA NMF | 0,0954 | 0,0698 | −0,0255 | −0,0257 | [−0,0320; −0,0194] | −0,0255 | [−0,0317; −0,0194] | −0,0255 | A (gabungan + Nadeau-Bengio) | gabungan saja |
| Lama ΔO SVD | 0,0487 | 0,0334 | −0,0153 | −0,0147 | [−0,0207; −0,0086] | −0,0153 | [−0,0215; −0,0092] | −0,0150 | A (gabungan + Nadeau-Bengio) | gabungan saja |
| Lama ΔO NMF | 0,0487 | 0,0343 | −0,0144 | −0,0138 | [−0,0171; −0,0105] | −0,0144 | [−0,0170; −0,0119] | −0,0140 | C (tidak signifikan pada analisis gabungan) | tidak berbeda |
| Baru ΔG SVD | 0,0197 | 0,0210 | 0,0013 | 0,0011 | [−0,0068; 0,0089] | 0,0013 | [−0,0081; 0,0107] | 0,0017 | - | tidak berbeda |
| Baru ΔG NMF | 0,0197 | 0,0262 | 0,0066 | 0,0055 | [−0,0130; 0,0241] | 0,0066 | [−0,0136; 0,0267] | 0,0075 | - | tidak berbeda |
| Baru ΔA SVD | 0,1057 | 0,1119 | 0,0062 | 0,0055 | [−0,0093; 0,0203] | 0,0062 | [−0,0093; 0,0217] | 0,0062 | - | tidak berbeda |
| Baru ΔA NMF | 0,1057 | 0,1222 | 0,0166 | 0,0156 | [−0,0117; 0,0428] | 0,0166 | [−0,0116; 0,0447] | 0,0163 | - | tidak berbeda |
| Baru ΔO SVD | 0,0709 | 0,0763 | 0,0054 | 0,0017 | [−0,0141; 0,0175] | 0,0054 | [−0,0095; 0,0204] | 0,0018 | - | tidak berbeda |
| Baru ΔO NMF | 0,0709 | 0,0784 | 0,0075 | 0,0020 | [−0,0273; 0,0312] | 0,0075 | [−0,0192; 0,0343] | 0,0001 | - | tidak berbeda |

- Kolom Baseline = confound.baseline_points (rata-rata titik 5 fold); kolom SVD/NMF = analysis.aggregate (rata-rata titik 5 fold). Kolom selisih dan IK = confound.decisions[...].mean_diff.mean, yaitu rata-rata antar fold dari RATA-RATA REPLIKAT BOOTSTRAP selisih gap (src.analysis._diff_test: mean = d.mean() atas 9.999 replikat), dengan IK Nadeau-Bengio atas 5 nilai per fold itu. Gap adalah fungsi max/abs dari rata-rata kelompok sehingga rata-rata bootstrap-nya bias ke atas terhadap nilai titik, dan biasnya berbeda antara model dan baseline. Karena itu selisih di draft tidak sama dengan kolom model dikurangi kolom baseline (contoh SVD Lama ΔO: kolom 0,0334 − 0,0487 = −0,0153, sedangkan selisih tertulis −0,0147). Sebab (i) dan (ii) pada Lampiran B tidak berlaku: fold, sel, dan baris sama; nilai bukan dari pooled.confound (pooled SVD Lama ΔO = −0,0150).
- Rekomendasi: pakai satu estimasi untuk nilai dan selisih, yaitu titik per fold. Selisih = rata-rata selisih titik per fold (sama persis dengan kolom model − kolom baseline) dengan IK Nadeau-Bengio atas 5 selisih titik per fold. Konvensi ini sama dengan Tabel 4.2 dan Tabel 4.4 (diverifikasi pada X-4.2 dan X-4.4). Kolom tingkat tetap dari inference_summary (tidak diturunkan ulang). Nilai pengganti ada di tabel sumber_kolom_tabel_4_6 (kolom 'disarankan').

## T-04. Uji F2 dan F8-relatif bertingkat A atau C

Status: **cocok**

Kunci JSON: `analysis.inference_summary.tests.F2`, `analysis.inference_summary.tests['F8-relatif']`, `analysis.inference_summary.evidence_tiers`, `analysis.alpha_effect.per_seed`, `analysis.confound.relative.per_seed`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| F2: jumlah hasil A (Tabel 4.1) | 4 | 4 | cocok | `inference_summary.evidence_tiers['F2']` |
| F2: jumlah hasil C (Tabel 4.1) | 1 | 1 | cocok | `inference_summary.evidence_tiers['F2']` |
| F8-relatif: jumlah hasil A (Tabel 4.1) | 3 | 3 | cocok | `inference_summary.evidence_tiers['F8-relatif']` |
| F8-relatif: jumlah hasil C (Tabel 4.1) | 3 | 3 | cocok | `inference_summary.evidence_tiers['F8-relatif']` |

**F2**

| uji | tingkat | status | arah_gabungan | selisih_gabungan | selisih_per_fold_rata2 | IK95_NB_per_fold | p_NB | p_NB_holm | putusan_per_fold | putusan_gabungan |
|---|---|---|---|---|---|---|---|---|---|---|
| SVD|warm|a2|gap_gender | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0 | 0,0017 | 0,0017 | [0,0012; 0,0022] | 0,0008 | 0,0369 | tidak berbeda | tidak berbeda |
| NMF|warm|a4|gap_gender | A (gabungan + Nadeau-Bengio) | robust | 1 | 0,0040 | 0,0040 | [0,0027; 0,0053] | 0,0011 | 0,0473 | naik | naik |
| NMF|warm|a8|gap_gender | A (gabungan + Nadeau-Bengio) | robust | 1 | 0,0066 | 0,0066 | [0,0048; 0,0084] | 0,0005 | 0,0224 | naik | naik |
| NMF|cold|a1|gap_gender | A (gabungan + Nadeau-Bengio) | gabungan saja | 1 | 0,0376 | 0,0354 | [0,0269; 0,0438] | 0,0003 | 0,0150 | tidak berbeda | naik |
| NMF|cold|a2|gap_gender | A (gabungan + Nadeau-Bengio) | gabungan saja | 1 | 0,0349 | 0,0326 | [0,0232; 0,0421] | 0,0007 | 0,0306 | tidak berbeda | naik |

**F8-relatif**

| uji | tingkat | status | arah_gabungan | selisih_gabungan | selisih_per_fold_rata2 | IK95_NB_per_fold | p_NB | p_NB_holm | putusan_per_fold | putusan_gabungan |
|---|---|---|---|---|---|---|---|---|---|---|
| SVD|warm|rgap_gender | A (gabungan + Nadeau-Bengio) | robust | 1 | 0,0128 | 0,0128 | [0,0078; 0,0178] | 0,0021 | 0,0166 | naik | naik |
| SVD|warm|rgap_age_ref | A (gabungan + Nadeau-Bengio) | gabungan saja | -1 | −0,0355 | −0,0356 | [−0,0416; −0,0297] | 0,0001 | 0,0009 | tidak berbeda | turun |
| SVD|warm|rgap_occ | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0 | −0,0172 | −0,0166 | [−0,0252; −0,0080] | 0,0058 | 0,0405 | tidak berbeda | tidak berbeda |
| NMF|warm|rgap_gender | A (gabungan + Nadeau-Bengio) | robust | 1 | 0,0131 | 0,0131 | [0,0088; 0,0173] | 0,0011 | 0,0096 | naik | naik |
| NMF|warm|rgap_age_ref | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0 | −0,0284 | −0,0286 | [−0,0362; −0,0210] | 0,0005 | 0,0052 | tidak berbeda | tidak berbeda |
| NMF|warm|rgap_occ | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0 | −0,0156 | −0,0153 | [−0,0199; −0,0108] | 0,0007 | 0,0074 | tidak berbeda | tidak berbeda |

- Arah: +1 = naik (m(α) > m(0) untuk F2; model > baseline untuk F8-relatif), −1 = turun, 0 = tidak signifikan pada analisis gabungan. Tingkat C berarti tidak signifikan pada analisis gabungan tetapi signifikan pada uji per fold atau Nadeau-Bengio. IK adalah IK NB atas rata-rata bootstrap per fold (per_seed[*].mean), sama dengan konvensi kolom selisih Tabel 4.6.

## T-06. Enam baris F1: p_holm (gabungan dan NB), arah, jumlah fold signifikan; asal p = 0,14

Status: **cocok (sebagian kunci tidak ditemukan)**

Kunci JSON: `analysis.inference_summary.tests.F1`, `analysis.h1.decisions`, `analysis.h1.per_seed`, `analysis.pooled.h1.decisions`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| F1 cold|gap_gender tingkat (Tabel 4.4: B, NMF lebih besar) | B | B | cocok | `inference_summary.tests.F1['cold|gap_gender']` |
| F1 cold|gap_gender arah (−1 = NMF lebih bias) | -1 | -1 | cocok | `inference_summary.tests.F1['cold|gap_gender'].arah` |
| p_holm analisis gabungan F1 | n/a | – | tidak ditemukan | `analysis.pooled.h1 (per_seed dibuang oleh _strip_missing)` |
| p = 0,14 untuk selisih MAE pengguna lama SVD − NMF | 0,14 | 0,14 | cocok | `dihitung: uji t Nadeau-Bengio atas 5 selisih MAE titik per fold (analysis.table)` |

**F1**

| uji | p_holm_NB | p_NB | p_holm_gabungan | putusan_gabungan | selisih_gabungan | arah_gabungan | tingkat | status | fold_sig_SVD_lebih_bias | fold_sig_NMF_lebih_bias | putusan_per_fold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| warm|gap_gender | 1,0000 | 0,7905 |  | tidak berbeda | −0,0002 | 0 | - | tidak berbeda | 0 | 0 | tidak berbeda |
| warm|gap_age_ref | 0,5651 | 0,1074 |  | tidak berbeda | −0,0048 | 0 | - | tidak berbeda | 0 | 0 | tidak berbeda |
| warm|gap_occ | 1,0000 | 0,5927 |  | tidak berbeda | −0,0011 | 0 | - | tidak berbeda | 0 | 0 | tidak berbeda |
| cold|gap_gender | 1,0000 | 0,3196 |  | turun | −0,0058 | -1 | B (gabungan saja) | gabungan saja | 0 | 0 | tidak berbeda |
| cold|gap_age_ref | 0,5651 | 0,0942 |  | tidak berbeda | −0,0101 | 0 | - | tidak berbeda | 0 | 0 | tidak berbeda |
| cold|gap_occ | 1,0000 | 0,9597 |  | tidak berbeda | 0,0017 | 0 | - | tidak berbeda | 0 | 0 | tidak berbeda |

- p = 0,14 direproduksi oleh uji t terkoreksi Nadeau-Bengio (faktor 1/5 + 1/4, df = 4) atas selisih MAE titik per fold (p = 0.1404); bukan uji t berpasangan biasa (p = 0.0512) dan bukan Wilcoxon. Uji ini tidak tersimpan di JSON karena MAE bukan metrik keluarga F1; tuliskan sumbernya di naskah sebagai uji deskriptif.
- p_holm analisis gabungan tidak tersimpan: pooled_analysis memanggil _strip_missing yang membuang per_seed (tempat p dan p_holm). Yang tersedia: putusan gabungan (naik/turun/tidak berbeda) dan selisih gabungan.

## X-4.2. Tabel 4.2 (α = 0): MAE, RMSE, P@10, Baseline, selisih SVD − NMF [IK NB]

Status: **cocok**

Kunci JSON: `analysis.aggregate`, `analysis.table`, `W3 baseline_full_summary.csv`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| Lama MAE SVD | 0,6700 | 0,6700 | cocok | `aggregate[warm,SVD,a0].mae` |
| Lama MAE NMF | 0,6706 | 0,6706 | cocok | `aggregate[warm,NMF,a0].mae` |
| Lama MAE selisih | −0,0006 | −0,0006 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama MAE IK bawah | −0,0015 | −0,0015 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama MAE IK atas | 0,0003 | 0,0003 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama RMSE SVD | 0,8541 | 0,8541 | cocok | `aggregate[warm,SVD,a0].rmse` |
| Lama RMSE NMF | 0,8472 | 0,8472 | cocok | `aggregate[warm,NMF,a0].rmse` |
| Lama RMSE selisih | 0,0069 | 0,0069 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama RMSE IK bawah | 0,0061 | 0,0061 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama RMSE IK atas | 0,0077 | 0,0077 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama P10 SVD | 0,0713 | 0,0713 | cocok | `aggregate[warm,SVD,a0].p10` |
| Lama P10 NMF | 0,1042 | 0,1042 | cocok | `aggregate[warm,NMF,a0].p10` |
| Lama P10 selisih | −0,0329 | −0,0329 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama P10 IK bawah | −0,0341 | −0,0341 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama P10 IK atas | −0,0317 | −0,0317 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru MAE SVD | 0,7908 | 0,7908 | cocok | `aggregate[cold,SVD,a0].mae` |
| Baru MAE NMF | 0,8102 | 0,8102 | cocok | `aggregate[cold,NMF,a0].mae` |
| Baru MAE selisih | −0,0194 | −0,0194 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru MAE IK bawah | −0,0251 | −0,0251 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru MAE IK atas | −0,0136 | −0,0136 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru RMSE SVD | 0,9824 | 0,9824 | cocok | `aggregate[cold,SVD,a0].rmse` |
| Baru RMSE NMF | 0,9960 | 0,9960 | cocok | `aggregate[cold,NMF,a0].rmse` |
| Baru RMSE selisih | −0,0135 | −0,0135 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru RMSE IK bawah | −0,0196 | −0,0196 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru RMSE IK atas | −0,0074 | −0,0074 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru P10 SVD | 0,2061 | 0,2061 | cocok | `aggregate[cold,SVD,a0].p10` |
| Baru P10 NMF | 0,2394 | 0,2394 | cocok | `aggregate[cold,NMF,a0].p10` |
| Baru P10 selisih | −0,0333 | −0,0333 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru P10 IK bawah | −0,0484 | −0,0484 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru P10 IK atas | −0,0182 | −0,0182 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama MAE Baseline | 0,7193 | 0,7193 | cocok | `confound.baseline_points['baseline|warm|mae']` |
| Baru MAE Baseline | 0,7803 | 0,7803 | cocok | `confound.baseline_points['baseline|cold|mae']` |
| Lama RMSE Baseline (baru dari W3; draft '–') | 0,9086 | – | dilaporkan | `03_baseline_rerun/baseline_full_summary.csv` |
| Lama P10 Baseline (baru dari W3; draft '–') | 0,0517 | – | dilaporkan | `03_baseline_rerun/baseline_full_summary.csv` |
| Baru RMSE Baseline (baru dari W3; draft '–') | 0,9829 | – | dilaporkan | `03_baseline_rerun/baseline_full_summary.csv` |
| Baru P10 Baseline (baru dari W3; draft '–') | 0,1803 | – | dilaporkan | `03_baseline_rerun/baseline_full_summary.csv` |

- Selisih dan IK di Tabel 4.2 = rata-rata selisih titik per fold dengan IK Nadeau-Bengio; kolom '–' Baseline kini dapat diisi dari W3 (lihat T-27).

## X-4.3. Tabel 4.3: MAE per kelompok pengguna lama, α = 0 (SVD / NMF)

Status: **cocok**

Kunci JSON: `W1 01_pergroup/pergroup.json records[path=warm, alpha=0].groups.*.mean`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| F SVD | 0,6963 | 0,6963 | cocok | `pergroup.json records[warm,SVD,a0].groups.gender['F'].mean` |
| F NMF | 0,6971 | 0,6971 | cocok | `pergroup.json records[warm,NMF,a0].groups.gender['F'].mean` |
| M SVD | 0,6614 | 0,6614 | cocok | `pergroup.json records[warm,SVD,a0].groups.gender['M'].mean` |
| M NMF | 0,6619 | 0,6619 | cocok | `pergroup.json records[warm,NMF,a0].groups.gender['M'].mean` |
| Under 18 SVD | 0,7335 | 0,7335 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['Under 18'].mean` |
| Under 18 NMF | 0,7384 | 0,7384 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['Under 18'].mean` |
| 18-24 SVD | 0,6950 | 0,6950 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['18-24'].mean` |
| 18-24 NMF | 0,6959 | 0,6959 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['18-24'].mean` |
| 25-34 SVD | 0,6685 | 0,6685 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['25-34'].mean` |
| 25-34 NMF | 0,6686 | 0,6686 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['25-34'].mean` |
| 35-44 SVD | 0,6573 | 0,6573 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['35-44'].mean` |
| 35-44 NMF | 0,6578 | 0,6578 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['35-44'].mean` |
| 45-49 SVD | 0,6537 | 0,6537 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['45-49'].mean` |
| 45-49 NMF | 0,6543 | 0,6543 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['45-49'].mean` |
| 50-55 SVD | 0,6527 | 0,6527 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['50-55'].mean` |
| 50-55 NMF | 0,6540 | 0,6540 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['50-55'].mean` |
| 56+ SVD | 0,6550 | 0,6550 | cocok | `pergroup.json records[warm,SVD,a0].groups.age_group['56+'].mean` |
| 56+ NMF | 0,6549 | 0,6549 | cocok | `pergroup.json records[warm,NMF,a0].groups.age_group['56+'].mean` |
| Keahlian tinggi SVD | 0,6651 | 0,6651 | cocok | `pergroup.json records[warm,SVD,a0].groups.occ_group['Keahlian tinggi'].mean` |
| Keahlian tinggi NMF | 0,6655 | 0,6655 | cocok | `pergroup.json records[warm,NMF,a0].groups.occ_group['Keahlian tinggi'].mean` |
| Keahlian menengah SVD | 0,6665 | 0,6665 | cocok | `pergroup.json records[warm,SVD,a0].groups.occ_group['Keahlian menengah'].mean` |
| Keahlian menengah NMF | 0,6672 | 0,6672 | cocok | `pergroup.json records[warm,NMF,a0].groups.occ_group['Keahlian menengah'].mean` |
| Pelajar/mahasiswa SVD | 0,6982 | 0,6982 | cocok | `pergroup.json records[warm,SVD,a0].groups.occ_group['Pelajar/mahasiswa'].mean` |
| Pelajar/mahasiswa NMF | 0,6998 | 0,6998 | cocok | `pergroup.json records[warm,NMF,a0].groups.occ_group['Pelajar/mahasiswa'].mean` |
| Tidak bekerja SVD | 0,6801 | 0,6801 | cocok | `pergroup.json records[warm,SVD,a0].groups.occ_group['Tidak bekerja'].mean` |
| Tidak bekerja NMF | 0,6835 | 0,6835 | cocok | `pergroup.json records[warm,NMF,a0].groups.occ_group['Tidak bekerja'].mean` |
| Tidak terklasifikasi SVD | 0,6597 | 0,6597 | cocok | `pergroup.json records[warm,SVD,a0].groups.occ_group['Tidak terklasifikasi'].mean` |
| Tidak terklasifikasi NMF | 0,6590 | 0,6590 | cocok | `pergroup.json records[warm,NMF,a0].groups.occ_group['Tidak terklasifikasi'].mean` |


## X-4.4. Tabel 4.4 (F1, α = 0): SVD, NMF, selisih [IK NB], tingkat

Status: **cocok**

Kunci JSON: `analysis.aggregate`, `analysis.table`, `analysis.h1.decisions`, `analysis.inference_summary.tests.F1`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| Lama ΔG SVD | 0,0349 | 0,0349 | cocok | `aggregate[warm,SVD,a0].gap_gender` |
| Lama ΔG NMF | 0,0352 | 0,0352 | cocok | `aggregate[warm,NMF,a0].gap_gender` |
| Lama ΔG selisih | −0,0002 | −0,0002 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔG IK bawah | −0,0024 | −0,0024 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔG IK atas | 0,0019 | 0,0019 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔG tingkat | - | - | cocok | `inference_summary.tests.F1['warm|gap_gender']` |
| Lama ΔA SVD | 0,0650 | 0,0650 | cocok | `aggregate[warm,SVD,a0].gap_age_ref` |
| Lama ΔA NMF | 0,0698 | 0,0698 | cocok | `aggregate[warm,NMF,a0].gap_age_ref` |
| Lama ΔA selisih | −0,0048 | −0,0048 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔA IK bawah | −0,0112 | −0,0112 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔA IK atas | 0,0016 | 0,0016 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔA tingkat | - | - | cocok | `inference_summary.tests.F1['warm|gap_age_ref']` |
| Lama ΔO SVD | 0,0334 | 0,0334 | cocok | `aggregate[warm,SVD,a0].gap_occ` |
| Lama ΔO NMF | 0,0343 | 0,0343 | cocok | `aggregate[warm,NMF,a0].gap_occ` |
| Lama ΔO selisih | −0,0009 | −0,0009 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔO IK bawah | −0,0048 | −0,0048 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔO IK atas | 0,0030 | 0,0030 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Lama ΔO tingkat | - | - | cocok | `inference_summary.tests.F1['warm|gap_occ']` |
| Baru ΔG SVD | 0,0210 | 0,0210 | cocok | `aggregate[cold,SVD,a0].gap_gender` |
| Baru ΔG NMF | 0,0262 | 0,0262 | cocok | `aggregate[cold,NMF,a0].gap_gender` |
| Baru ΔG selisih | −0,0052 | −0,0052 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔG IK bawah | −0,0161 | −0,0161 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔG IK atas | 0,0056 | 0,0056 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔG tingkat | B | B | cocok | `inference_summary.tests.F1['cold|gap_gender']` |
| Baru ΔA SVD | 0,1119 | 0,1119 | cocok | `aggregate[cold,SVD,a0].gap_age_ref` |
| Baru ΔA NMF | 0,1222 | 0,1222 | cocok | `aggregate[cold,NMF,a0].gap_age_ref` |
| Baru ΔA selisih | −0,0104 | −0,0104 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔA IK bawah | −0,0238 | −0,0238 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔA IK atas | 0,0030 | 0,0030 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔA tingkat | - | - | cocok | `inference_summary.tests.F1['cold|gap_age_ref']` |
| Baru ΔO SVD | 0,0763 | 0,0763 | cocok | `aggregate[cold,SVD,a0].gap_occ` |
| Baru ΔO NMF | 0,0784 | 0,0784 | cocok | `aggregate[cold,NMF,a0].gap_occ` |
| Baru ΔO selisih | −0,0021 | −0,0021 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔO IK bawah | −0,0165 | −0,0165 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔO IK atas | 0,0123 | 0,0123 | cocok | `NB atas selisih titik per fold (analysis.table)` |
| Baru ΔO tingkat | - | - | cocok | `inference_summary.tests.F1['cold|gap_occ']` |

**titik_vs_bootstrap**

| uji | selisih_titik | IK_NB_titik | selisih_bootstrap_h1 | IK_NB_bootstrap |
|---|---|---|---|---|
| warm|gap_gender | −0,0002 | [−0,0024; 0,0019] | −0,0002 | [−0,0024; 0,0019] |
| warm|gap_age_ref | −0,0048 | [−0,0112; 0,0016] | −0,0048 | [−0,0112; 0,0016] |
| warm|gap_occ | −0,0009 | [−0,0048; 0,0030] | −0,0009 | [−0,0050; 0,0033] |
| cold|gap_gender | −0,0052 | [−0,0161; 0,0056] | −0,0044 | [−0,0153; 0,0064] |
| cold|gap_age_ref | −0,0104 | [−0,0238; 0,0030] | −0,0101 | [−0,0229; 0,0027] |
| cold|gap_occ | −0,0021 | [−0,0165; 0,0123] | −0,0003 | [−0,0151; 0,0145] |

- Tabel 4.4 memakai selisih titik per fold (= kolom SVD − kolom NMF) dengan IK NB, berbeda dengan Tabel 4.6 yang memakai rata-rata bootstrap (lihat T-01). h1.decisions[...].mean_diff_SVD_minus_NMF berisi rata-rata bootstrap (mis. Baru ΔG −0,0044, bukan −0,0052).

## T-11. F8-relatif untuk ΔA dan ΔO, kedua model, kedua jalur

Status: **cocok**

Kunci JSON: `analysis.inference_summary.tests['F8-relatif']`, `analysis.confound.relative`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| SVD|warm|rgap_age_ref tersedia | A (gabungan + Nadeau-Bengio) | – | dilaporkan | `inference_summary.tests['F8-relatif']['SVD|warm|rgap_age_ref']` |
| SVD|warm|rgap_occ tersedia | C (tidak signifikan pada analisis gabungan) | – | dilaporkan | `inference_summary.tests['F8-relatif']['SVD|warm|rgap_occ']` |
| SVD|cold|rgap_age_ref tersedia | - | – | dilaporkan | `inference_summary.tests['F8-relatif']['SVD|cold|rgap_age_ref']` |
| SVD|cold|rgap_occ tersedia | - | – | dilaporkan | `inference_summary.tests['F8-relatif']['SVD|cold|rgap_occ']` |
| NMF|warm|rgap_age_ref tersedia | C (tidak signifikan pada analisis gabungan) | – | dilaporkan | `inference_summary.tests['F8-relatif']['NMF|warm|rgap_age_ref']` |
| NMF|warm|rgap_occ tersedia | C (tidak signifikan pada analisis gabungan) | – | dilaporkan | `inference_summary.tests['F8-relatif']['NMF|warm|rgap_occ']` |
| NMF|cold|rgap_age_ref tersedia | - | – | dilaporkan | `inference_summary.tests['F8-relatif']['NMF|cold|rgap_age_ref']` |
| NMF|cold|rgap_occ tersedia | - | – | dilaporkan | `inference_summary.tests['F8-relatif']['NMF|cold|rgap_occ']` |

**F8_relatif_dA_dO**

| uji | selisih_per_fold | IK95_NB | selisih_gabungan | arah | tingkat | status | p_NB_holm | fold_naik | fold_turun |
|---|---|---|---|---|---|---|---|---|---|
| SVD|warm|rgap_age_ref | −0,0356 | [−0,0416; −0,0297] | −0,0355 | -1 | A (gabungan + Nadeau-Bengio) | gabungan saja | 0,0009 | 0 | 0 |
| SVD|warm|rgap_occ | −0,0166 | [−0,0252; −0,0080] | −0,0172 | 0 | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0,0405 | 0 | 0 |
| SVD|cold|rgap_age_ref | 0,0051 | [−0,0140; 0,0242] | 0,0060 | 0 | - | tidak berbeda | 1,0000 | 0 | 0 |
| SVD|cold|rgap_occ | 0,0007 | [−0,0196; 0,0211] | 0,0012 | 0 | - | tidak berbeda | 1,0000 | 0 | 0 |
| NMF|warm|rgap_age_ref | −0,0286 | [−0,0362; −0,0210] | −0,0284 | 0 | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0,0052 | 0 | 0 |
| NMF|warm|rgap_occ | −0,0153 | [−0,0199; −0,0108] | −0,0156 | 0 | C (tidak signifikan pada analisis gabungan) | tidak berbeda | 0,0074 | 0 | 0 |
| NMF|cold|rgap_age_ref | 0,0141 | [−0,0206; 0,0488] | 0,0151 | 0 | - | tidak berbeda | 1,0000 | 0 | 0 |
| NMF|cold|rgap_occ | −0,0015 | [−0,0388; 0,0358] | −0,0028 | 0 | - | tidak berbeda | 1,0000 | 0 | 0 |

- Pada ΔA dan ΔO relatif: A = 1, C = 3, – = 4. Hasil A/C seluruhnya pada jalur pengguna lama; jalur pengguna baru tidak signifikan. Jumlah keluarga penuh (termasuk ΔG) dicocokkan pada T-04.
- Status 'cocok' berarti seluruh kunci ditemukan dan konsisten dengan hitungan Tabel 4.1 (lihat T-04); Lampiran A tidak memuat angka per uji untuk butir ini.

## T-16. Definisi kesesuaian tanda pada kedalaman sama (84%) dan k sama (14%), n = 100

Status: **cocok**

Kunci JSON: `analysis.evt_robustness.summary`, `analysis.evt_robustness.per_config`, `src/analysis.py: evt_robustness`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| kesesuaian tanda, kedalaman data sama | 0,84 | 0,84 | cocok | `evt_robustness.summary.share_same_sign_same_depth` |
| kesesuaian tanda, k sama | 0,14 | 0,14 | cocok | `evt_robustness.summary.share_same_sign_same_k` |
| n | 100 | 100 | cocok | `evt_robustness.summary.n` |

- Unit n = baris (model × α × fold × gender) jalur pengguna lama, k terpilih, pengodean full: 2 × 5 × 5 × 2 = 100. Setiap baris memakai jumlah eksposur Top-100 kelompok gender itu (curves.exposure_counts).
- 'k sama': tanda Pickands stabil (rata-rata atas k = 1% sampai 5% dari jumlah film terekspos) dibandingkan dengan tanda Moment pada rentang k yang sama. 'Kedalaman data sama': Pickands(k) memakai statistik terurut hingga X(4k), sehingga pembandingnya Moment pada k' = 4k (rentang 4% sampai 20%). Proporsi = banyak baris dengan sign(Pickands) = sign(Moment) dibagi n.
- Putusan JSON: TIDAK ROBUST: Pickands(k) berubah monoton dengan kedalaman k (tanpa wilayah stabil). Delta-xi tidak dipakai untuk klaim keadilan dan dilaporkan sebagai temuan diagnostik (median drift Spearman 0,980). Kesesuaian 84% memenuhi ambang 0,8, tetapi drift > 0,5 membuat putusan TIDAK ROBUST.

## R-03. Proporsi Moment negatif 98,5% (F) dan 100% (M): rentang k, jumlah sel, konsistensi dengan Tabel 4.17

Status: **cocok**

Kunci JSON: `analysis.evt_agreement`, `analysis.evt_sensitivity`, `src/config.py EVT_K_LO/EVT_K_HI`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| Moment negatif F | 0,985 | 0,985 | cocok | `evt_agreement.share_moment_negative_F` |
| Moment negatif M | 1,000 | 1,000 | cocok | `evt_agreement.share_moment_negative_M` |
| jumlah sel | 330 | 330 | cocok | `evt_agreement.n_cells` |
| rentang k bawah (EVT_K_LO) | 0,01 | 0,01 | cocok | `config.EVT_K_LO` |
| rentang k atas (EVT_K_HI) | 0,05 | 0,05 | cocok | `config.EVT_K_HI` |
| Tabel 4.17 Moment M rentang 5-20% (SVD, α = 0) | 0,029 | 0,029 | cocok | `evt_sensitivity.results['SVD|a0']['M|0.05-0.2|moment']` |

- Proporsi Moment negatif dihitung pada rentang k utama 1% sampai 5% (moment_negative_* dari exposure_block, E.stable dengan EVT_K_LO/HI) atas 330 sel = seluruh baris jalur pengguna lama dengan variant '-' (2 model × 5 k × 5 α × 5 fold = 250 pengodean full, ditambah 2 model × 4 α × 5 fold × 2 pengodean hanya-anggota = 80), bukan hanya k terpilih.
- Tabel 4.17 memakai rentang 5% sampai 20% (uji sensitivitas, k terpilih, rata-rata fold). Pada rentang utama 1% sampai 5% Moment M SVD α = 0 = −0,084 (negatif), sedangkan pada 5% sampai 20% = 0,029 (positif). Kedua angka konsisten: tanda Moment bergantung pada kedalaman k. Naskah perlu menyebut rentang k pada setiap angka.

## T-15. Asal MDE asimtotik 0,91 dan MDE bootstrap 0,11

Status: **cocok**

Kunci JSON: `analysis.evt_precision.results`, `src/analysis.py: evt_precision, _pickands_asym_sd`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| MDE asimtotik (SVD, α = 0) | 0,91 | 0,91 | cocok | `evt_precision.results['SVD|a0'].mde_asym` |
| MDE bootstrap (SVD, α = 0) | 0,11 | 0,11 | cocok | `evt_precision.results['SVD|a0'].mde_boot` |

**semua_konfigurasi**

| konfigurasi | mde_asym | mde_boot | observed_dxi | xi_F | xi_M | boot_sd_F | boot_sd_M | asym_sd_F | asym_sd_M |
|---|---|---|---|---|---|---|---|---|---|
| SVD|a0 | 0,9061 | 0,1140 | 0,1142 | 0,1256 | 0,0115 | 0,0301 | 0,0268 | 0,2345 | 0,2227 |
| SVD|a1 | 0,9108 | 0,1196 | 0,0791 | 0,0914 | 0,0124 | 0,0372 | 0,0209 | 0,2367 | 0,2228 |
| SVD|a2 | 0,9149 | 0,1271 | 0,0893 | 0,1323 | 0,0736 | 0,0409 | 0,0196 | 0,2383 | 0,2233 |
| SVD|a4 | 0,9291 | 0,1179 | 0,1471 | 0,1496 | 0,1048 | 0,0364 | 0,0209 | 0,2424 | 0,2264 |
| SVD|a8 | 0,9521 | 0,1318 | 0,1036 | 0,1080 | 0,1046 | 0,0410 | 0,0224 | 0,2492 | 0,2310 |
| NMF|a0 | 0,9256 | 0,1156 | 0,0641 | 0,0450 | 0,0091 | 0,0348 | 0,0215 | 0,2408 | 0,2263 |
| NMF|a1 | 0,9615 | 0,1305 | 0,0412 | 0,0859 | 0,0447 | 0,0391 | 0,0238 | 0,2505 | 0,2346 |
| NMF|a2 | 0,9808 | 0,1172 | 0,0747 | 0,1366 | 0,0753 | 0,0351 | 0,0220 | 0,2569 | 0,2378 |
| NMF|a4 | 1,0085 | 0,1048 | 0,0754 | 0,1267 | 0,0852 | 0,0299 | 0,0222 | 0,2649 | 0,2438 |
| NMF|a8 | 1,0555 | 0,1237 | 0,0784 | 0,0940 | 0,1158 | 0,0364 | 0,0247 | 0,2789 | 0,2533 |

- Konfigurasi: jalur pengguna lama, k terpilih (SVD k = 20), α = 0, eksposur Top-100, rata-rata 5 fold. MDE = (z0,975 + z0,80) × sqrt(SD_F² + SD_M²) = (1,960 + 0,842) × sqrt(SD_F² + SD_M²), daya 80%, α 5% dua sisi.
- MDE asimtotik: SD Pickands asimtotik (Dekkers & de Haan, 1989), Var = ξ²(2^(2ξ+1) + 1) / [2(2^ξ − 1) ln 2]² / k, dengan k = 3% (tengah rentang 1% sampai 5%) × jumlah film terekspos kelompok. MDE bootstrap: SD replikat bootstrap ξ (999 replikat, bobot pengguna sama) per gender. Selisih besar keduanya menunjukkan bootstrap pengguna tidak menangkap ragam estimator yang diprediksi teori asimtotik.

## N-05. Arti 'sel' pada Tabel 4.18

Status: **cocok**

Kunci JSON: `analysis.evt_robustness.per_config`, `analysis.evt_robustness.summary.n`, `analysis.evt_agreement.n_cells`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| n baris evt_robustness | 100 | 100 | cocok | `evt_robustness.summary.n` |
| baris per_config | 20 | 20 | cocok | `len(evt_robustness.per_config)` |
| n_cells evt_agreement | 330 | 330 | cocok | `evt_agreement.n_cells` |

- Pada evt_robustness (Tabel 4.18, kesesuaian 84%/14%) satu 'sel' = model × α × fold × gender pada jalur pengguna lama, k terpilih, pengodean full (100 sel); per_config merata-ratakan 5 fold menjadi 20 baris model × α × gender. Pada evt_agreement (Moment negatif, R-03) satu 'sel' = satu sel eksperimen jalur pengguna lama (model × k × α × fold × pengodean; 330 sel), gender F dan M dihitung terpisah. Naskah perlu membedakan kedua arti ini.

## T-23. A(α) member-only per α dan A(α) full

Status: **cocok**

Kunci JSON: `analysis.aggregate (amp_gender, warm)`, `analysis.amplification`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| SVD member5 (α 0 sampai 8) maks | −0,0038 | −0,0038 | cocok | `aggregate amp_gender SVD member5` |
| SVD member5 (α 0 sampai 8) min | −0,0053 | −0,0053 | cocok | `aggregate amp_gender SVD member5` |
| NMF member5 (α 0 sampai 8) min | 0,0005 | 0,0005 | cocok | `aggregate amp_gender NMF member5` |
| NMF member5 (α 0 sampai 8) maks | 0,0014 | 0,0014 | cocok | `aggregate amp_gender NMF member5` |
| NMF membermean α = 8 | 0,0004 | 0,0004 | cocok | `aggregate amp_gender NMF membermean a8` |
| A(α) − A(0) full SVD|a1 | 0,0502 | 0,0502 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a1)` |
| IK bawah SVD|a1 | 0,0385 | 0,0385 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a1)` |
| IK atas SVD|a1 | 0,0620 | 0,0620 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a1)` |
| A(α) − A(0) full SVD|a8 | 0,0655 | 0,0655 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a8)` |
| IK bawah SVD|a8 | 0,0554 | 0,0554 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a8)` |
| IK atas SVD|a8 | 0,0756 | 0,0756 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, SVD|a8)` |
| A(α) − A(0) full NMF|a1 | 0,0765 | 0,0765 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a1)` |
| IK bawah NMF|a1 | 0,0693 | 0,0693 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a1)` |
| IK atas NMF|a1 | 0,0836 | 0,0836 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a1)` |
| A(α) − A(0) full NMF|a8 | 0,1068 | 0,1068 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a8)` |
| IK bawah NMF|a8 | 0,0955 | 0,0955 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a8)` |
| IK atas NMF|a8 | 0,1181 | 0,1181 | cocok | `NB atas selisih titik per fold amp_gender (analysis.table, NMF|a8)` |

**A_alpha_member_only**

| model | k | encoding | A(a=0) | A(a=1) | A(a=2) | A(a=4) | A(a=8) |
|---|---|---|---|---|---|---|---|
| SVD | 20 | member5 | −0,0038 | −0,0038 | −0,0039 | −0,0043 | −0,0053 |
| SVD | 20 | membermean | −0,0038 | −0,0038 | −0,0038 | −0,0039 | −0,0041 |
| NMF | 200 | member5 | 0,0014 | 0,0011 | 0,0010 | 0,0007 | 0,0005 |
| NMF | 200 | membermean | 0,0014 | 0,0013 | 0,0012 | 0,0009 | 0,0004 |

**A_full_titik_vs_bootstrap**

| uji | titik_per_fold | IK_NB_titik | bootstrap_JSON (amplification.decisions) | IK_NB_bootstrap |
|---|---|---|---|---|
| SVD|a1 | 0,0502 | [0,0385; 0,0620] | 0,0502 | [0,0385; 0,0620] |
| SVD|a8 | 0,0655 | [0,0554; 0,0756] | 0,0654 | [0,0553; 0,0755] |
| NMF|a1 | 0,0765 | [0,0693; 0,0836] | 0,0764 | [0,0693; 0,0836] |
| NMF|a8 | 0,1068 | [0,0955; 0,1181] | 0,1068 | [0,0954; 0,1181] |

- Rentang di draft cocok untuk pengodean member5 (termasuk α = 0). Pada membermean: SVD −0,0038 sampai −0,0041, NMF 0,0004 sampai 0,0014. Angka 'A(α) full' di draft adalah efek A(α) − A(0) (keluarga F4), bukan A(α) mentah, dihitung dari selisih titik per fold dengan IK NB. amplification.decisions di JSON menyimpan rata-rata bootstrap yang berbeda pada digit keempat (mis. SVD α = 8: 0,0654 vs 0,0655); naskah sebaiknya menyebut bahwa nilai berasal dari selisih titik.

## N-02. Seluruh uji F3b-ablasi (64): nama, metrik, nilai, tingkat; tanda 11 hasil B dan hasil A

Status: **cocok**

Kunci JSON: `analysis.inference_summary.tests['F3b-ablation']`, `analysis.new_user_profile.ablation`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| jumlah uji | 64 | 64 | cocok | `len(inference_summary.tests['F3b-ablation'])` |
| jumlah hasil B | 11 | 11 | cocok | `evidence_tiers['F3b-ablation']` |
| jumlah hasil A | 8,0000 | – | dilaporkan | `evidence_tiers['F3b-ablation']` |

**F3b_ablation**

| uji | encoding | model | alpha | metrik | selisih_per_fold (profil - Default) | selisih_gabungan | arah | tingkat | status | tanda |
|---|---|---|---|---|---|---|---|---|---|---|
| member5|SVD|a1|mae | member5 | SVD | a1 | mae | −0,0065 | −0,0064 | -1 | B (gabungan saja) | robust | B |
| member5|SVD|a1|gap_gender | member5 | SVD | a1 | gap_gender | −0,0014 | −0,0025 | 0 | - | tidak berbeda |  |
| member5|SVD|a1|gap_age_ref | member5 | SVD | a1 | gap_age_ref | −0,0041 | −0,0044 | 0 | - | tidak berbeda |  |
| member5|SVD|a1|gap_occ | member5 | SVD | a1 | gap_occ | 0,0002 | 0,0008 | 0 | - | tidak berbeda |  |
| member5|SVD|a2|mae | member5 | SVD | a2 | mae | −0,0058 | −0,0058 | -1 | B (gabungan saja) | robust | B |
| member5|SVD|a2|gap_gender | member5 | SVD | a2 | gap_gender | −0,0012 | −0,0022 | 0 | - | tidak berbeda |  |
| member5|SVD|a2|gap_age_ref | member5 | SVD | a2 | gap_age_ref | −0,0037 | −0,0039 | 0 | - | tidak berbeda |  |
| member5|SVD|a2|gap_occ | member5 | SVD | a2 | gap_occ | 0,0002 | 0,0008 | 0 | - | tidak berbeda |  |
| member5|SVD|a4|mae | member5 | SVD | a4 | mae | −0,0047 | −0,0047 | -1 | B (gabungan saja) | robust | B |
| member5|SVD|a4|gap_gender | member5 | SVD | a4 | gap_gender | −0,0009 | −0,0016 | 0 | - | tidak berbeda |  |
| member5|SVD|a4|gap_age_ref | member5 | SVD | a4 | gap_age_ref | −0,0031 | −0,0033 | 0 | - | tidak berbeda |  |
| member5|SVD|a4|gap_occ | member5 | SVD | a4 | gap_occ | 0,0001 | 0,0004 | 0 | - | tidak berbeda |  |
| member5|SVD|a8|mae | member5 | SVD | a8 | mae | −0,0038 | −0,0037 | -1 | B (gabungan saja) | robust | B |
| member5|SVD|a8|gap_gender | member5 | SVD | a8 | gap_gender | −0,0007 | −0,0013 | 0 | - | tidak berbeda |  |
| member5|SVD|a8|gap_age_ref | member5 | SVD | a8 | gap_age_ref | −0,0030 | −0,0032 | 0 | - | tidak berbeda |  |
| member5|SVD|a8|gap_occ | member5 | SVD | a8 | gap_occ | −0,0001 | −0,0000 | 0 | - | tidak berbeda |  |
| member5|NMF|a1|mae | member5 | NMF | a1 | mae | −0,0172 | −0,0172 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| member5|NMF|a1|gap_gender | member5 | NMF | a1 | gap_gender | −0,0027 | −0,0035 | 0 | - | tidak berbeda |  |
| member5|NMF|a1|gap_age_ref | member5 | NMF | a1 | gap_age_ref | −0,0047 | −0,0045 | 0 | - | tidak berbeda |  |
| member5|NMF|a1|gap_occ | member5 | NMF | a1 | gap_occ | −0,0016 | 0,0001 | 0 | - | tidak berbeda |  |
| member5|NMF|a2|mae | member5 | NMF | a2 | mae | −0,0161 | −0,0161 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| member5|NMF|a2|gap_gender | member5 | NMF | a2 | gap_gender | −0,0027 | −0,0035 | 0 | - | tidak berbeda |  |
| member5|NMF|a2|gap_age_ref | member5 | NMF | a2 | gap_age_ref | −0,0050 | −0,0049 | 0 | - | tidak berbeda |  |
| member5|NMF|a2|gap_occ | member5 | NMF | a2 | gap_occ | −0,0017 | −0,0002 | 0 | - | tidak berbeda |  |
| member5|NMF|a4|mae | member5 | NMF | a4 | mae | −0,0152 | −0,0151 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| member5|NMF|a4|gap_gender | member5 | NMF | a4 | gap_gender | −0,0028 | −0,0037 | 0 | - | tidak berbeda |  |
| member5|NMF|a4|gap_age_ref | member5 | NMF | a4 | gap_age_ref | −0,0056 | −0,0055 | 0 | - | tidak berbeda |  |
| member5|NMF|a4|gap_occ | member5 | NMF | a4 | gap_occ | −0,0019 | −0,0006 | 0 | - | tidak berbeda |  |
| member5|NMF|a8|mae | member5 | NMF | a8 | mae | −0,0143 | −0,0143 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| member5|NMF|a8|gap_gender | member5 | NMF | a8 | gap_gender | −0,0029 | −0,0038 | 0 | - | tidak berbeda |  |
| member5|NMF|a8|gap_age_ref | member5 | NMF | a8 | gap_age_ref | −0,0063 | −0,0062 | 0 | - | tidak berbeda |  |
| member5|NMF|a8|gap_occ | member5 | NMF | a8 | gap_occ | −0,0022 | −0,0011 | 0 | - | tidak berbeda |  |
| membermean|SVD|a1|mae | membermean | SVD | a1 | mae | 0,0005 | 0,0005 | 1 | B (gabungan saja) | gabungan saja | B |
| membermean|SVD|a1|gap_gender | membermean | SVD | a1 | gap_gender | 0,0005 | 0,0006 | 0 | - | tidak berbeda |  |
| membermean|SVD|a1|gap_age_ref | membermean | SVD | a1 | gap_age_ref | −0,0036 | −0,0039 | -1 | B (gabungan saja) | gabungan saja | B |
| membermean|SVD|a1|gap_occ | membermean | SVD | a1 | gap_occ | −0,0013 | −0,0021 | 0 | - | tidak berbeda |  |
| membermean|SVD|a2|mae | membermean | SVD | a2 | mae | 0,0009 | 0,0009 | 1 | B (gabungan saja) | robust | B |
| membermean|SVD|a2|gap_gender | membermean | SVD | a2 | gap_gender | 0,0004 | 0,0004 | 0 | - | tidak berbeda |  |
| membermean|SVD|a2|gap_age_ref | membermean | SVD | a2 | gap_age_ref | −0,0030 | −0,0033 | -1 | B (gabungan saja) | gabungan saja | B |
| membermean|SVD|a2|gap_occ | membermean | SVD | a2 | gap_occ | −0,0009 | −0,0016 | 0 | - | tidak berbeda |  |
| membermean|SVD|a4|mae | membermean | SVD | a4 | mae | 0,0012 | 0,0012 | 1 | B (gabungan saja) | robust | B |
| membermean|SVD|a4|gap_gender | membermean | SVD | a4 | gap_gender | 0,0002 | 0,0002 | 0 | - | tidak berbeda |  |
| membermean|SVD|a4|gap_age_ref | membermean | SVD | a4 | gap_age_ref | −0,0021 | −0,0024 | -1 | B (gabungan saja) | gabungan saja | B |
| membermean|SVD|a4|gap_occ | membermean | SVD | a4 | gap_occ | −0,0004 | −0,0008 | 0 | - | tidak berbeda |  |
| membermean|SVD|a8|mae | membermean | SVD | a8 | mae | 0,0014 | 0,0013 | 1 | B (gabungan saja) | robust | B |
| membermean|SVD|a8|gap_gender | membermean | SVD | a8 | gap_gender | −0,0002 | −0,0004 | 0 | - | tidak berbeda |  |
| membermean|SVD|a8|gap_age_ref | membermean | SVD | a8 | gap_age_ref | −0,0010 | −0,0013 | 0 | - | tidak berbeda |  |
| membermean|SVD|a8|gap_occ | membermean | SVD | a8 | gap_occ | 0,0001 | −0,0001 | 0 | - | tidak berbeda |  |
| membermean|NMF|a1|mae | membermean | NMF | a1 | mae | −0,0136 | −0,0135 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| membermean|NMF|a1|gap_gender | membermean | NMF | a1 | gap_gender | −0,0007 | −0,0008 | 0 | - | tidak berbeda |  |
| membermean|NMF|a1|gap_age_ref | membermean | NMF | a1 | gap_age_ref | −0,0075 | −0,0076 | 0 | - | tidak berbeda |  |
| membermean|NMF|a1|gap_occ | membermean | NMF | a1 | gap_occ | −0,0040 | −0,0045 | 0 | - | tidak berbeda |  |
| membermean|NMF|a2|mae | membermean | NMF | a2 | mae | −0,0131 | −0,0131 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| membermean|NMF|a2|gap_gender | membermean | NMF | a2 | gap_gender | −0,0008 | −0,0010 | 0 | - | tidak berbeda |  |
| membermean|NMF|a2|gap_age_ref | membermean | NMF | a2 | gap_age_ref | −0,0074 | −0,0076 | 0 | - | tidak berbeda |  |
| membermean|NMF|a2|gap_occ | membermean | NMF | a2 | gap_occ | −0,0038 | −0,0042 | 0 | - | tidak berbeda |  |
| membermean|NMF|a4|mae | membermean | NMF | a4 | mae | −0,0126 | −0,0126 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| membermean|NMF|a4|gap_gender | membermean | NMF | a4 | gap_gender | −0,0010 | −0,0013 | 0 | - | tidak berbeda |  |
| membermean|NMF|a4|gap_age_ref | membermean | NMF | a4 | gap_age_ref | −0,0074 | −0,0076 | 0 | - | tidak berbeda |  |
| membermean|NMF|a4|gap_occ | membermean | NMF | a4 | gap_occ | −0,0036 | −0,0039 | 0 | - | tidak berbeda |  |
| membermean|NMF|a8|mae | membermean | NMF | a8 | mae | −0,0122 | −0,0121 | -1 | A (gabungan + Nadeau-Bengio) | robust | A |
| membermean|NMF|a8|gap_gender | membermean | NMF | a8 | gap_gender | −0,0012 | −0,0015 | 0 | - | tidak berbeda |  |
| membermean|NMF|a8|gap_age_ref | membermean | NMF | a8 | gap_age_ref | −0,0073 | −0,0075 | 0 | - | tidak berbeda |  |
| membermean|NMF|a8|gap_occ | membermean | NMF | a8 | gap_occ | −0,0034 | −0,0036 | 0 | - | tidak berbeda |  |

- Draft hanya menyebut 11 hasil B; JSON juga memuat 8 hasil A yang perlu disebut.

## R-04. ΔO SVD pengguna lama: 0,0334 (aggregate) vs 0,0331 (dari Tabel 4.3)

Status: **cocok**

Kunci JSON: `analysis.aggregate`, `W1 pergroup.json gaps.gap_occ`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| (a) mean_of_fold_gaps | 0,0334 | 0,0334 | cocok | `pergroup.json records[warm,SVD,a0].gaps.gap_occ.mean_of_fold_gaps` |
| (b) gap_of_mean_groups (tanpa pembulatan) | 0,0332 | – | dilaporkan | `pergroup.json records[warm,SVD,a0].gaps.gap_occ.gap_of_mean_groups` |
| (b) dari MAE kelompok yang dibulatkan 4 desimal (seperti Tabel 4.3) | 0,0331 | 0,0331 | cocok | `pergroup.json groups.occ_group[*].mean dibulatkan 4 desimal` |
| aggregate | 0,0334 | 0,0334 | cocok | `aggregate[warm,SVD,a0].gap_occ` |

- Tanpa pembulatan (b) = 0,03315 yang dibulatkan menjadi 0,0332; angka 0,0331 di draft muncul karena dihitung dari nilai Tabel 4.3 yang sudah dibulatkan.
- Perbedaan berasal dari urutan operasi: (a) maks − min dihitung per fold lalu dirata-rata; (b) MAE kelompok dirata-rata dulu lalu maks − min. Karena kelompok terburuk/terbaik tidak selalu sama di setiap fold, (a) ≥ (b). Naskah perlu menyebut bahwa kesenjangan pada tabel adalah rata-rata kesenjangan per fold, bukan kesenjangan dari rata-rata kelompok di Tabel 4.3.

## T-27. RMSE dan P@10 baseline sebelumnya tidak tersedia; nilainya dari W3

Status: **tidak ditemukan**

Kunci JSON: `src/evaluation.py: baseline_cell`, `analysis.confound.baseline_points`, `03_baseline_rerun/baseline_full_summary.csv`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| RMSE baseline di JSON utama | n/a | – | tidak ditemukan | `confound.baseline_points (hanya gap, gap relatif, dan mae)` |
| Lama rmse (W3, rata-rata 5 fold; SD 0,0009) | 0,9086 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Lama p10 (W3, rata-rata 5 fold; SD 0,0036) | 0,0517 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Lama p10_nothr (W3, rata-rata 5 fold; SD 0,0036) | 0,0517 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Lama dp_g (W3, rata-rata 5 fold; SD 0,0016) | 0,0128 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Lama dp_u (W3, rata-rata 5 fold; SD 0,0056) | 0,1547 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Lama dp_o (W3, rata-rata 5 fold; SD 0,0034) | 0,0346 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru rmse (W3, rata-rata 5 fold; SD 0,0046) | 0,9829 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru p10 (W3, rata-rata 5 fold; SD 0,0087) | 0,1803 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru p10_nothr (W3, rata-rata 5 fold; SD 0,0087) | 0,1803 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru dp_g (W3, rata-rata 5 fold; SD 0,0054) | 0,0103 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru dp_u (W3, rata-rata 5 fold; SD 0,0188) | 0,1614 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |
| Baru dp_o (W3, rata-rata 5 fold; SD 0,0298) | 0,0716 | – | dilaporkan | `03_baseline_rerun/baseline_full_fold{0..4}.json` |

- RMSE sebenarnya sudah dihitung baseline_cell (accuracy_block menulis point['rmse'] ke cache_v3.3/baseline__s*.pkl), tetapi analysis.confound hanya mengekspor gap, gap relatif, dan MAE ke baseline_points, sehingga RMSE tidak sampai ke JSON. DP dan P@10 memang tidak pernah dihitung: baseline_cell tidak memanggil dp_block dan tidak membangun daftar Top-N.
- P@10 baseline sama dengan P@10 tanpa ambang popularitas pada kedua jalur: regularisasi b_i BaselineOnly menyusutkan bias film yang jarang dirating, sehingga 10 film teratas sudah memiliki ≥ 20 rating.
- Status 'tidak ditemukan' = RMSE/DP/P@10 baseline tidak ada di JSON utama (kunci yang dicari: analysis.confound.baseline_points); nilai pengganti dari W3.

## T-22. (opsional) Pasangan bobot sebanding: full α = 1 vs member5 α = 4; full α = 2 vs member5 α = 8

Status: **cocok**

Kunci JSON: `analysis.table kolom w_c, w_median_w, w_q10_w, w_q90_w`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| member5 α terdekat dengan bobot median full α = 1 | 4 | 4 | cocok | `table.w_median_w (median bobot relatif)` |
| member5 α terdekat dengan bobot median full α = 2 | 8 | 8 | cocok | `table.w_median_w (median bobot relatif)` |

**pasangan**

| model | encoding | alpha | w_c | w_median_w | w_q10_w | w_q90_w | mae | gap_gender | gap_age_ref | gap_occ |
|---|---|---|---|---|---|---|---|---|---|---|
| SVD | full | 1 | 14,0000 | 0,1542 | 0,0419 | 0,3933 | 0,6713 | 0,0353 | 0,0704 | 0,0335 |
| SVD | member5 | 4 | 3,0000 | 0,1351 | 0,0361 | 0,3572 | 0,6708 | 0,0346 | 0,0661 | 0,0335 |
| SVD | full | 2 | 14,0000 | 0,2672 | 0,0805 | 0,5646 | 0,6737 | 0,0367 | 0,0750 | 0,0350 |
| SVD | member5 | 8 | 3,0000 | 0,2381 | 0,0698 | 0,5264 | 0,6710 | 0,0345 | 0,0658 | 0,0336 |
| NMF | full | 1 | 14,0000 | 0,1542 | 0,0419 | 0,3933 | 0,6705 | 0,0359 | 0,0717 | 0,0342 |
| NMF | member5 | 4 | 3,0000 | 0,1351 | 0,0361 | 0,3572 | 0,6709 | 0,0345 | 0,0706 | 0,0346 |
| NMF | full | 2 | 14,0000 | 0,2672 | 0,0805 | 0,5646 | 0,6723 | 0,0373 | 0,0746 | 0,0349 |
| NMF | member5 | 8 | 3,0000 | 0,2381 | 0,0698 | 0,5264 | 0,6713 | 0,0343 | 0,0714 | 0,0348 |

- full α = 1: w_median 0,154; member5 α = 4: w_median 0,135 (selisih relatif 12%).
- full α = 2: w_median 0,267; member5 α = 8: w_median 0,238 (selisih relatif 11%).

## T-14. (opsional) Jumlah rating setiap judul Top-10 (Tabel 4.13)

Status: **dilaporkan**

Kunci JSON: `analysis.rankings`, `data/ml-1m/ratings.dat`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| baris Top-10 profil contoh (α 0, 1, 8) | 340,0000 | – | dilaporkan | `analysis.rankings[*][profil]` |

**top10_jumlah_rating**

| ranking | profil | rank | movieId | title | n_rating_ml1m |
|---|---|---|---|---|---|
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 3 | 527 | Schindler's List (1993) | 2304 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 5 | 858 | Godfather, The (1972) | 2223 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 6 | 904 | Rear Window (1954) | 1050 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 7 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 8 | 745 | Close Shave, A (1995) | 657 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| SVD|a0|default | M|18-24|Pelajar/mahasiswa | 10 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 3 | 527 | Schindler's List (1993) | 2304 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 4 | 858 | Godfather, The (1972) | 2223 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 6 | 904 | Rear Window (1954) | 1050 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 7 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 8 | 745 | Close Shave, A (1995) | 657 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| SVD|a1|default | M|18-24|Pelajar/mahasiswa | 10 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 3 | 858 | Godfather, The (1972) | 2223 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 4 | 527 | Schindler's List (1993) | 2304 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 5 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 6 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 7 | 3338 | For All Mankind (1989) | 27 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 8 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 9 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|gender | M|18-24|Pelajar/mahasiswa | 10 | 1262 | Great Escape, The (1963) | 696 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 3 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 4 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 6 | 2858 | American Beauty (1999) | 3428 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 7 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 8 | 2959 | Fight Club (1999) | 1451 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 9 | 527 | Schindler's List (1993) | 2304 |
| SVD|a1|age | M|18-24|Pelajar/mahasiswa | 10 | 2329 | American History X (1998) | 640 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 2 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 4 | 1202 | Withnail and I (1987) | 72 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 5 | 911 | Charade (1963) | 306 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 6 | 556 | War Room, The (1993) | 132 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 7 | 1913 | Picnic at Hanging Rock (1975) | 167 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 8 | 1172 | Cinema Paradiso (1988) | 615 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 9 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|occ | M|18-24|Pelajar/mahasiswa | 10 | 2329 | American History X (1998) | 640 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 1 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 2 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 6 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 7 | 2858 | American Beauty (1999) | 3428 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 8 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 9 | 2959 | Fight Club (1999) | 1451 |
| SVD|a1|gender_age | M|18-24|Pelajar/mahasiswa | 10 | 2571 | Matrix, The (1999) | 2590 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 2 | 1202 | Withnail and I (1987) | 72 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 4 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 5 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 6 | 602 | Great Day in Harlem, A (1994) | 41 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 7 | 858 | Godfather, The (1972) | 2223 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 8 | 556 | War Room, The (1993) | 132 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 9 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 10 | 1172 | Cinema Paradiso (1988) | 615 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 4 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 5 | 1202 | Withnail and I (1987) | 72 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 6 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 7 | 911 | Charade (1963) | 306 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 8 | 556 | War Room, The (1993) | 132 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 9 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a1|age_occ | M|18-24|Pelajar/mahasiswa | 10 | 2329 | American History X (1998) | 640 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 2 | 1202 | Withnail and I (1987) | 72 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 4 | 2905 | Sanjuro (1962) | 69 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 6 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 7 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 8 | 2920 | Children of Paradise (Les enfants du paradis) (1945) | 100 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 9 | 602 | Great Day in Harlem, A (1994) | 41 |
| SVD|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 10 | 556 | War Room, The (1993) | 132 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 3 | 527 | Schindler's List (1993) | 2304 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 4 | 858 | Godfather, The (1972) | 2223 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 6 | 904 | Rear Window (1954) | 1050 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 7 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 8 | 1148 | Wrong Trousers, The (1993) | 882 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 9 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a8|default | M|18-24|Pelajar/mahasiswa | 10 | 745 | Close Shave, A (1995) | 657 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 3 | 858 | Godfather, The (1972) | 2223 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 4 | 527 | Schindler's List (1993) | 2304 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 5 | 3338 | For All Mankind (1989) | 27 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 6 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 7 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 8 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 9 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| SVD|a8|gender | M|18-24|Pelajar/mahasiswa | 10 | 1262 | Great Escape, The (1963) | 696 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 3 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 4 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 6 | 2858 | American Beauty (1999) | 3428 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 7 | 527 | Schindler's List (1993) | 2304 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 8 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 9 | 1136 | Monty Python and the Holy Grail (1974) | 1599 |
| SVD|a8|age | M|18-24|Pelajar/mahasiswa | 10 | 668 | Pather Panchali (1955) | 47 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 2 | 568 | Bhaji on the Beach (1993) | 35 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 4 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 5 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 6 | 326 | To Live (Huozhe) (1994) | 61 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 7 | 1900 | Children of Heaven, The (Bacheha-Ye Aseman) (1997) | 61 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 8 | 2329 | American History X (1998) | 640 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 9 | 858 | Godfather, The (1972) | 2223 |
| SVD|a8|occ | M|18-24|Pelajar/mahasiswa | 10 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 3 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 4 | 1529 | Nowhere (1997) | 31 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 5 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 6 | 2858 | American Beauty (1999) | 3428 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 7 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 8 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 9 | 1136 | Monty Python and the Holy Grail (1974) | 1599 |
| SVD|a8|gender_age | M|18-24|Pelajar/mahasiswa | 10 | 858 | Godfather, The (1972) | 2223 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 2 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 3 | 326 | To Live (Huozhe) (1994) | 61 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 4 | 602 | Great Day in Harlem, A (1994) | 41 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 5 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 6 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 7 | 858 | Godfather, The (1972) | 2223 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 8 | 2571 | Matrix, The (1999) | 2590 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 9 | 1202 | Withnail and I (1987) | 72 |
| SVD|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 10 | 568 | Bhaji on the Beach (1993) | 35 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 2 | 568 | Bhaji on the Beach (1993) | 35 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 4 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 6 | 1202 | Withnail and I (1987) | 72 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 7 | 3782 | Shaft's Big Score! (1972) | 44 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 8 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 9 | 3787 | Shower (Xizhao) (1999) | 63 |
| SVD|a8|age_occ | M|18-24|Pelajar/mahasiswa | 10 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 2 | 2905 | Sanjuro (1962) | 69 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 4 | 1202 | Withnail and I (1987) | 72 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 5 | 3781 | Shaft in Africa (1973) | 29 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 6 | 568 | Bhaji on the Beach (1993) | 35 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 7 | 2937 | Palm Beach Story, The (1942) | 104 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 8 | 602 | Great Day in Harlem, A (1994) | 41 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 9 | 1529 | Nowhere (1997) | 31 |
| SVD|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 10 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 3 | 527 | Schindler's List (1993) | 2304 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 5 | 858 | Godfather, The (1972) | 2223 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 6 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 7 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 8 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 9 | 904 | Rear Window (1954) | 1050 |
| NMF|a0|default | M|18-24|Pelajar/mahasiswa | 10 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 1 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 2 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 5 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 6 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 7 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 8 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 9 | 904 | Rear Window (1954) | 1050 |
| NMF|a1|default | M|18-24|Pelajar/mahasiswa | 10 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 2 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 4 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 5 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 6 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 7 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 8 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 9 | 3338 | For All Mankind (1989) | 27 |
| NMF|a1|gender | M|18-24|Pelajar/mahasiswa | 10 | 1262 | Great Escape, The (1963) | 696 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 1 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 2 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 4 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 5 | 2858 | American Beauty (1999) | 3428 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 6 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 7 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 8 | 2329 | American History X (1998) | 640 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 9 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| NMF|a1|age | M|18-24|Pelajar/mahasiswa | 10 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 3 | 2329 | American History X (1998) | 640 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 5 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 6 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 7 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 8 | 745 | Close Shave, A (1995) | 657 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a1|occ | M|18-24|Pelajar/mahasiswa | 10 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 2 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 4 | 2858 | American Beauty (1999) | 3428 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 6 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 7 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 8 | 1136 | Monty Python and the Holy Grail (1974) | 1599 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 9 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|gender_age | M|18-24|Pelajar/mahasiswa | 10 | 2571 | Matrix, The (1999) | 2590 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 4 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 6 | 2571 | Matrix, The (1999) | 2590 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 7 | 2329 | American History X (1998) | 640 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 8 | 1213 | GoodFellas (1990) | 1657 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 9 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|gender_occ | M|18-24|Pelajar/mahasiswa | 10 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 3 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 4 | 2329 | American History X (1998) | 640 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 6 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 7 | 2858 | American Beauty (1999) | 3428 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 8 | 527 | Schindler's List (1993) | 2304 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 9 | 745 | Close Shave, A (1995) | 657 |
| NMF|a1|age_occ | M|18-24|Pelajar/mahasiswa | 10 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 5 | 2329 | American History X (1998) | 640 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 6 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 7 | 858 | Godfather, The (1972) | 2223 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 8 | 2858 | American Beauty (1999) | 3428 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 9 | 2571 | Matrix, The (1999) | 2590 |
| NMF|a1|gender_age_occ | M|18-24|Pelajar/mahasiswa | 10 | 1213 | GoodFellas (1990) | 1657 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 3 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 5 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 6 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 7 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 8 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 9 | 904 | Rear Window (1954) | 1050 |
| NMF|a8|default | M|18-24|Pelajar/mahasiswa | 10 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 2 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 4 | 2019 | Seven Samurai (The Magnificent Seven) (Shichinin no samurai) (1954) | 628 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 5 | 1198 | Raiders of the Lost Ark (1981) | 2514 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 6 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 7 | 260 | Star Wars: Episode IV - A New Hope (1977) | 2991 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 8 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|gender | M|18-24|Pelajar/mahasiswa | 10 | 3338 | For All Mankind (1989) | 27 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 2 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 4 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 5 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 6 | 2858 | American Beauty (1999) | 3428 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 7 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 8 | 745 | Close Shave, A (1995) | 657 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|age | M|18-24|Pelajar/mahasiswa | 10 | 1136 | Monty Python and the Holy Grail (1974) | 1599 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 3 | 568 | Bhaji on the Beach (1993) | 35 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 4 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 5 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 6 | 2329 | American History X (1998) | 640 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 7 | 745 | Close Shave, A (1995) | 657 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 8 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 9 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|occ | M|18-24|Pelajar/mahasiswa | 10 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 1 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 2 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 4 | 2858 | American Beauty (1999) | 3428 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 5 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 6 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 7 | 1196 | Star Wars: Episode V - The Empire Strikes Back (1980) | 2990 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 8 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 9 | 1136 | Monty Python and the Holy Grail (1974) | 1599 |
| NMF|a8|gender_age | M|18-24|Pelajar/mahasiswa | 10 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 2 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 4 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 5 | 326 | To Live (Huozhe) (1994) | 61 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 6 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 7 | 2571 | Matrix, The (1999) | 2590 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 8 | 2937 | Palm Beach Story, The (1942) | 104 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 9 | 527 | Schindler's List (1993) | 2304 |
| NMF|a8|gender_occ | M|18-24|Pelajar/mahasiswa | 10 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 2 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 3 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 5 | 568 | Bhaji on the Beach (1993) | 35 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 6 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 7 | 2329 | American History X (1998) | 640 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 8 | 2858 | American Beauty (1999) | 3428 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 9 | 1148 | Wrong Trousers, The (1993) | 882 |
| NMF|a8|age_occ | M|18-24|Pelajar/mahasiswa | 10 | 745 | Close Shave, A (1995) | 657 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 1 | 583 | Dear Diary (Caro Diario) (1994) | 28 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 2 | 2905 | Sanjuro (1962) | 69 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 3 | 318 | Shawshank Redemption, The (1994) | 2227 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 4 | 50 | Usual Suspects, The (1995) | 1783 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 5 | 2324 | Life Is Beautiful (La Vita è bella) (1997) | 1152 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 6 | 2858 | American Beauty (1999) | 3428 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 7 | 2571 | Matrix, The (1999) | 2590 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 8 | 1529 | Nowhere (1997) | 31 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 9 | 858 | Godfather, The (1972) | 2223 |
| NMF|a8|gender_age_occ | M|18-24|Pelajar/mahasiswa | 10 | 2329 | American History X (1998) | 640 |

- Profil contoh M|18-24|Pelajar/mahasiswa, fold 0, k terpilih. Jumlah rating = seluruh ratings.dat (bukan hanya data latih fold). Lampiran A tidak memuat angka draft untuk butir ini.

## X-4.1. Tabel 4.1: F4 8 dari 8 naik pada ≥ 4 dari 5 fold

Status: **cocok**

Kunci JSON: `analysis.amplification.decisions`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| F4 jumlah uji naik pada ≥ 4 fold | 8 | 8 | cocok | `amplification.decisions[*].n_sig_positive` |
| F4 jumlah uji | 8 | 8 | cocok | `amplification.decisions` |


## X-4.11. Tabel 4.11: baseline jalur pengguna baru

Status: **cocok**

Kunci JSON: `analysis.confound.baseline_points`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| Baseline baru mae | 0,7803 | 0,7803 | cocok | `confound.baseline_points['baseline|cold|mae']` |
| Baseline baru gap_gender | 0,0197 | 0,0197 | cocok | `confound.baseline_points['baseline|cold|gap_gender']` |
| Baseline baru gap_age_ref | 0,1057 | 0,1057 | cocok | `confound.baseline_points['baseline|cold|gap_age_ref']` |
| Baseline baru gap_occ | 0,0709 | 0,0709 | cocok | `confound.baseline_points['baseline|cold|gap_occ']` |


## X-4.14. Tabel 4.14: probe pekerjaan laten

Status: **cocok**

Kunci JSON: `analysis.leakage.results`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| SVD α = 0 | 0,220 | 0,220 | cocok | `leakage.results['SVD|utama|a0'].latent_bal_acc.mean` |
| SVD α = 0 IK bawah | 0,217 | 0,217 | cocok | `... .ci95_t[0]` |
| SVD α = 0 IK atas | 0,224 | 0,224 | cocok | `... .ci95_t[1]` |
| NMF α = 0 | 0,239 | 0,239 | cocok | `leakage.results['NMF|utama|a0'].latent_bal_acc.mean` |
| NMF α = 0 IK bawah | 0,232 | 0,232 | cocok | `... .ci95_t[0]` |
| NMF α = 0 IK atas | 0,246 | 0,246 | cocok | `... .ci95_t[1]` |
| SVD input gender + usia α = 1 | 0,298 | 0,298 | cocok | `leakage.results['SVD|input_gender_usia|a1']` |
| SVD input gender + usia α = 8 | 0,337 | 0,337 | cocok | `leakage.results['SVD|input_gender_usia|a8']` |
| NMF input gender + usia α = 1 | 0,319 | 0,319 | cocok | `leakage.results['NMF|input_gender_usia|a1']` |
| NMF input gender + usia α = 8 | 0,330 | 0,330 | cocok | `leakage.results['NMF|input_gender_usia|a8']` |
| pembanding (baseline probe) | 0,351 | 0,351 | cocok | `leakage.results[*].baseline_bal_acc.mean` |

- IK di Tabel 4.14 = IK t biasa atas 5 fold (ci95_t), bukan IK Nadeau-Bengio.

## W2-DP. Tabel 4.1 baris F1-ΔDP dan Tabel 4.5 (hasil W2)

Status: **dilaporkan**

Kunci JSON: `02_dp_test/dp_test.json`

| Pemeriksaan | Nilai JSON | Draft | Status | Kunci |
|---|---|---|---|---|
| warm|dp_g p_holm | 0,0136 | – | dilaporkan | `dp_test.json tests['warm|dp_g'].p_holm` |
| warm|dp_u p_holm | 0,0984 | – | dilaporkan | `dp_test.json tests['warm|dp_u'].p_holm` |
| warm|dp_o p_holm | 0,0984 | – | dilaporkan | `dp_test.json tests['warm|dp_o'].p_holm` |
| cold|dp_g p_holm | 0,1921 | – | dilaporkan | `dp_test.json tests['cold|dp_g'].p_holm` |
| cold|dp_u p_holm | 0,0021 | – | dilaporkan | `dp_test.json tests['cold|dp_u'].p_holm` |
| cold|dp_o p_holm | 0,0984 | – | dilaporkan | `dp_test.json tests['cold|dp_o'].p_holm` |

**F1_DeltaDP**

| uji | SVD | NMF | selisih | IK95_NB | p | p_holm | signifikan_holm | arah | fold_searah |
|---|---|---|---|---|---|---|---|---|---|
| warm|dp_g | 0,0094 | 0,0037 | 0,0057 | [0,0033; 0,0081] | 0,0027 | 0,0136 | True | SVD lebih timpang | 5 |
| warm|dp_u | 0,1299 | 0,1180 | 0,0119 | [0,0018; 0,0220] | 0,0304 | 0,0984 | False | - | 5 |
| warm|dp_o | 0,0201 | 0,0160 | 0,0040 | [0,0008; 0,0072] | 0,0246 | 0,0984 | False | - | 5 |
| cold|dp_g | 0,0082 | 0,0055 | 0,0026 | [−0,0020; 0,0073] | 0,1921 | 0,1921 | False | - | 4 |
| cold|dp_u | 0,0955 | 0,0552 | 0,0403 | [0,0304; 0,0503] | 0,0004 | 0,0021 | True | SVD lebih timpang | 5 |
| cold|dp_o | 0,0423 | 0,0264 | 0,0159 | [0,0017; 0,0301] | 0,0361 | 0,0984 | False | - | 5 |

- Lampiran A tidak memuat angka draft Tabel 4.5 dan baris F1-ΔDP Tabel 4.1, sehingga kecocokan perlu dibaca manual dari tabel di atas.
