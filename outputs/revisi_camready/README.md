# Keluaran revisi camera-ready BTS-I2C 2026

Dibuat otomatis oleh `revisi_camready/run_revisi.py`. Rincian di `manifest.json`.

| Folder | Isi | Pelatihan |
|---|---|---|
| R1/ | SVD vs NMF pada k yang sama, anchor reproduksi IV.A | tidak |
| R2/ | Sensitivitas fold 0 (fold bersih) dan cek split tuning | tidak |
| R3/ | Kelandaian optimum tuning | tidak |
| R4/ | Pencocokan jumlah pseudo-rating full vs member5 | tidak |
| R5/ | Nilai mentah dan verifikasi angka paper | tidak |
| T1/ | Tuning SVD tanpa bias (fold 0) | ya, 27 fit |
| T2/ | Sel SVD tanpa bias alpha = 0 (ke outputs/cache_revisi/) | ya, 10 sel |
| T3/ | Inferensi SVD tanpa bias | tidak |
| T4/ | (opsional) tuning per fold 1-4 | ya, 144 fit |

## Running terakhir (2026-12-16T08:53:36.193930+00:00)

- **T4**: OK (15267 dtk). {"SVD": "hasil jalur pengguna lama pada k terpilih identik dengan nested tuning", "NMF": "hasil jalur pengguna lama pada k terpilih identik dengan nested tuning"}

Berkas terlindungi tidak berubah: **True**

## Masalah

- tidak ada
