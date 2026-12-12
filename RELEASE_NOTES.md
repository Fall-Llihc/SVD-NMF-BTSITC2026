# Buku TA v1 (`buku-ta-v1`, Desember 2026)

Versi repositori yang dirujuk Lampiran A Buku TA "Analisis Bias Demografis pada SVD dan NMF dalam Sistem Rekomendasi Menggunakan Pendekatan Extreme Value Theory". Rilis ini tidak memuat pelatihan atau perhitungan eksperimen baru. Isinya bukti analisis pasca-eksperimen yang dipakai Bab 4.

## Isi baru

- `recall/`: skrip W1–W8 untuk analisis Bab 4 tanpa pelatihan SVD dan NMF (MAE per kelompok, uji F1-ΔDP, BaselineOnly per *fold*, atribut tunggal dan gabungan pengguna baru, verifikasi angka, uji Hipotesis Kedua per *fold*, gambar berlabel Indonesia).
- `outputs/bab4_recall/`: keluaran W1–W8 (tabel CSV/JSON, gambar PNG/PDF), `manifest.json`, dan `logs/`.
- `outputs/hasil_running_opsiC_v3_analisis_10des.json`: tahap analisis dijalankan ulang pada 10 Des 2026 dari cache sel yang sama.
- `src/plots_skripsi.py`, `PRD_Bab4_Recall_OpsiC_v3.md`, `requirements_freeze.txt`.

## Dua JSON

- `outputs/hasil_running_opsiC_v3.json` (4 Nov 2026, Python 3.11.18) tidak diubah dan tetap menjadi JSON utama buku (Tabel 3.1).
- `outputs/hasil_running_opsiC_v3_analisis_10des.json` (10 Des 2026, Python 3.14.7) berbeda dari JSON utama hanya pada orde 10⁻⁸ dan tidak mengubah putusan.

## Deviasi tambahan

- **Deviasi 32:** uji selisih ΔDP SVD dan NMF (F1-ΔDP, `recall/w2_dp_test.py`). Hasilnya temuan sekunder dan tidak mengubah putusan Hipotesis Pertama.
- **Deviasi 33:** uji Hipotesis Kedua per *fold* (`recall/w6_h2_test.py`) dengan korelasi Spearman parsial, Fisher-z, Nadeau-Bengio, dan koreksi Holm (6 uji). Tidak ada uji yang signifikan (p<sub>Holm</sub> terkecil 0,144), sehingga Hipotesis Kedua tidak didukung.

## Kebersihan

- `src/__pycache__/` dilepas dari pelacakan, dan `.gitignore` ditambahkan.
- README ditulis ulang dan memuat tabel pemetaan ke Buku TA.
