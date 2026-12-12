# Draf caption gambar recall Bab 4

Sumber baseline: W3 rerun (lulus pemeriksaan kewarasan). Seluruh angka berasal dari `tables/kombinasi_summary.csv` dan `tables/warm_vs_baseline_alpha0.csv`. Butir pola hanya mendeskripsikan angka; perbandingan dengan baseline tidak termasuk keluarga uji Bab 3.

## K_mae_full

**Gambar 4.x** MAE pengguna baru terhadap bobot α untuk Kombinasi 1, 2, dan 3 atribut input (pengodean full). Garis biru menunjukkan SVD dan garis oranye menunjukkan NMF; gaya garis dan penanda membedakan kategori input. Garis putus-putus abu-abu menunjukkan prediktor baseline (μ + b_i) dengan pita ±1 SD. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- SVD (k = 20), MAE rata-rata tingkat: Kombinasi 1 0,8062 (α = 1) sampai 0,8056 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 2 0,8100 (α = 1) sampai 0,8038 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 3 0,8120 (α = 1) sampai 0,8034 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun.
- NMF (k = 200), MAE rata-rata tingkat: Kombinasi 1 0,8157 (α = 1) sampai 0,8094 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 2 0,8137 (α = 1) sampai 0,8072 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 3 0,8116 (α = 1) sampai 0,8043 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun.
- Default (α = 0): SVD 0,7908, NMF 0,8102; baseline 0,7803.

## K_p10_full

**Gambar 4.x** Presisi Top-10 (ambang popularitas 20 rating) pengguna baru terhadap bobot α untuk Kombinasi 1, 2, dan 3 atribut input (pengodean full). Prediktor baseline memberikan satu daftar Top-10 yang sama untuk seluruh pengguna baru. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- SVD (k = 20), P@10 rata-rata tingkat: Kombinasi 1 0,1920 (α = 1) sampai 0,1797 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4; Kombinasi 2 0,1578 (α = 1) sampai 0,1375 (α = 8), tidak lebih tinggi dari baseline pada α > 0 mana pun; Kombinasi 3 0,1336 (α = 1) sampai 0,1010 (α = 8), tidak lebih tinggi dari baseline pada α > 0 mana pun.
- NMF (k = 200), P@10 rata-rata tingkat: Kombinasi 1 0,2225 (α = 1) sampai 0,2064 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8; Kombinasi 2 0,2029 (α = 1) sampai 0,1801 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4; Kombinasi 3 0,1894 (α = 1) sampai 0,1519 (α = 8), lebih tinggi dari baseline pada α = 1.
- Default (α = 0): SVD 0,2061, NMF 0,2394; baseline 0,1803.

## K_dp_full

**Gambar 4.x** Demographic Parity (selisih maksimum dan minimum proporsi prediksi ≥ 4,0 antar kelompok) pengguna baru untuk gender, usia, dan pekerjaan (baris) pada Kombinasi 1, 2, dan 3 atribut input (kolom), pengodean full. Nilai lebih kecil berarti proporsi prediksi tinggi lebih merata antar kelompok. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- DP gender: SVD dari 0,0082 (α = 0) menjadi 0,0182, 0,0252, 0,0292 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0055 (α = 0) menjadi 0,0588, 0,0692, 0,0732 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,0103.
- DP usia: SVD dari 0,0955 (α = 0) menjadi 0,0899, 0,1187, 0,1364 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0552 (α = 0) menjadi 0,1250, 0,1287, 0,1522 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,1614.
- DP pekerjaan: SVD dari 0,0423 (α = 0) menjadi 0,0599, 0,0933, 0,1165 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0264 (α = 0) menjadi 0,0890, 0,0711, 0,0778 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,0716.

## K_ringkasan_alpha1_full

**Gambar 4.x** Ringkasan MAE, P@10, dan DP gender pengguna baru pada α = 1 (pengodean full). Batang menunjukkan rata-rata kategori dalam satu tingkat kombinasi dengan galat ±1 SD antar fold; garis titik-titik berwarna menunjukkan skenario Default (α = 0) setiap model; garis putus-putus abu-abu menunjukkan prediktor baseline. Sumbu MAE tidak dimulai dari nol. k SVD = 20, k NMF = 200.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- MAE pada α = 1, Kombinasi 1 / 2 / 3: SVD 0,8062 / 0,8100 / 0,8120; NMF 0,8157 / 0,8137 / 0,8116 (baseline 0,7803).
- P@10 pada α = 1, Kombinasi 1 / 2 / 3: SVD 0,1920 / 0,1578 / 0,1336; NMF 0,2225 / 0,2029 / 0,1894 (baseline 0,1803).
- DP gender pada α = 1, Kombinasi 1 / 2 / 3: SVD 0,0081 / 0,0076 / 0,0098; NMF 0,0674 / 0,0794 / 0,0913 (baseline 0,0103).

## K_ringkasan_alpha8_full

**Gambar 4.x** Ringkasan MAE, P@10, dan DP gender pengguna baru pada α = 8 (pengodean full). Batang menunjukkan rata-rata kategori dalam satu tingkat kombinasi dengan galat ±1 SD antar fold; garis titik-titik berwarna menunjukkan skenario Default (α = 0) setiap model; garis putus-putus abu-abu menunjukkan prediktor baseline. Sumbu MAE tidak dimulai dari nol. k SVD = 20, k NMF = 200.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- MAE pada α = 8, Kombinasi 1 / 2 / 3: SVD 0,8056 / 0,8038 / 0,8034; NMF 0,8094 / 0,8072 / 0,8043 (baseline 0,7803).
- P@10 pada α = 8, Kombinasi 1 / 2 / 3: SVD 0,1797 / 0,1375 / 0,1010; NMF 0,2064 / 0,1801 / 0,1519 (baseline 0,1803).
- DP gender pada α = 8, Kombinasi 1 / 2 / 3: SVD 0,0182 / 0,0252 / 0,0292; NMF 0,0588 / 0,0692 / 0,0732 (baseline 0,0103).

## K_mae_member5

**Gambar 4.x** MAE pengguna baru terhadap bobot α untuk Kombinasi 1, 2, dan 3 atribut input (pengodean member5 (lampiran)). Garis biru menunjukkan SVD dan garis oranye menunjukkan NMF; gaya garis dan penanda membedakan kategori input. Garis putus-putus abu-abu menunjukkan prediktor baseline (μ + b_i) dengan pita ±1 SD. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. Pada pengodean member5 titik α = 0 tetap memakai baris Default pengodean full. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- SVD (k = 20), MAE rata-rata tingkat: Kombinasi 1 0,7841 (α = 1) sampai 0,7843 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 2 0,7839 (α = 1) sampai 0,7841 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 3 0,7838 (α = 1) sampai 0,7841 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun.
- NMF (k = 200), MAE rata-rata tingkat: Kombinasi 1 0,7910 (α = 1) sampai 0,7900 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 2 0,7908 (α = 1) sampai 0,7896 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun; Kombinasi 3 0,7906 (α = 1) sampai 0,7894 (α = 8), tidak lebih rendah dari baseline pada α > 0 mana pun.
- Default (α = 0): SVD 0,7908, NMF 0,8102; baseline 0,7803.

## K_p10_member5

**Gambar 4.x** Presisi Top-10 (ambang popularitas 20 rating) pengguna baru terhadap bobot α untuk Kombinasi 1, 2, dan 3 atribut input (pengodean member5 (lampiran)). Prediktor baseline memberikan satu daftar Top-10 yang sama untuk seluruh pengguna baru. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. Pada pengodean member5 titik α = 0 tetap memakai baris Default pengodean full. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- SVD (k = 20), P@10 rata-rata tingkat: Kombinasi 1 0,2042 (α = 1) sampai 0,2037 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8; Kombinasi 2 0,2049 (α = 1) sampai 0,2044 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8; Kombinasi 3 0,2054 (α = 1) sampai 0,2055 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8.
- NMF (k = 200), P@10 rata-rata tingkat: Kombinasi 1 0,2370 (α = 1) sampai 0,2236 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8; Kombinasi 2 0,2386 (α = 1) sampai 0,2231 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8; Kombinasi 3 0,2381 (α = 1) sampai 0,2226 (α = 8), lebih tinggi dari baseline pada α = 1, 2, 4, 8.
- Default (α = 0): SVD 0,2061, NMF 0,2394; baseline 0,1803.

## K_dp_member5

**Gambar 4.x** Demographic Parity (selisih maksimum dan minimum proporsi prediksi ≥ 4,0 antar kelompok) pengguna baru untuk gender, usia, dan pekerjaan (baris) pada Kombinasi 1, 2, dan 3 atribut input (kolom), pengodean member5 (lampiran). Nilai lebih kecil berarti proporsi prediksi tinggi lebih merata antar kelompok. Titik α = 0 pada setiap kategori adalah skenario Default (tanpa pseudo-item, pengodean full), karena tanpa pseudo-item seluruh kategori identik. Pada pengodean member5 titik α = 0 tetap memakai baris Default pengodean full. k SVD = 20, k NMF = 200; rata-rata 5 fold, pita ±1 SD antar fold.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- DP gender: SVD dari 0,0082 (α = 0) menjadi 0,0107, 0,0107, 0,0099 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0055 (α = 0) menjadi 0,0143, 0,0102, 0,0086 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,0103.
- DP usia: SVD dari 0,0955 (α = 0) menjadi 0,1402, 0,1360, 0,1353 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0552 (α = 0) menjadi 0,1126, 0,1114, 0,1150 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,1614.
- DP pekerjaan: SVD dari 0,0423 (α = 0) menjadi 0,0596, 0,0597, 0,0597 pada α = 8 untuk Kombinasi 1, 2, 3; NMF dari 0,0264 (α = 0) menjadi 0,0560, 0,0540, 0,0537 pada α = 8 untuk Kombinasi 1, 2, 3; baseline 0,0716.

## W_warm_vs_baseline_alpha0

**Gambar 4.x** Pengguna lama pada α = 0: MAE, DP (gender, usia, pekerjaan), dan P@10 untuk prediktor baseline (μ + b_u + b_i), SVD, dan NMF. Batang menunjukkan rata-rata 5 fold dengan galat ±1 SD. Sumbu MAE tidak dimulai dari nol. Selisih terhadap baseline dihitung per fold dengan IK 95% Nadeau-Bengio (deskriptif). k SVD = 20, k NMF = 200. Mendukung Tabel 4.2 dan Tabel 4.6.

Pola yang terbaca (deskriptif, bukan klaim signifikansi):

- MAE: baseline 0,7193; SVD 0,6700, selisih terhadap baseline −0,0493 [−0,0503; −0,0483]; NMF 0,6706, selisih terhadap baseline −0,0487 [−0,0498; −0,0477].
- P@10: baseline 0,0517; SVD 0,0713, selisih terhadap baseline +0,0197 [0,0134; 0,0259]; NMF 0,1042, selisih terhadap baseline +0,0526 [0,0463; 0,0588].
- DP usia: baseline 0,1547; SVD 0,1299, selisih terhadap baseline −0,0247 [−0,0375; −0,0120]; NMF 0,1180, selisih terhadap baseline −0,0367 [−0,0456; −0,0277].
