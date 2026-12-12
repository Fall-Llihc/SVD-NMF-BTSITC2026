"""
recall
======
Analisis post-hoc Bab 4 (PRD_Bab4_Recall_OpsiC_v3.md). Tidak melatih ulang SVD maupun NMF;
satu-satunya pelatihan adalah prediktor BaselineOnly (W3). Seluruh keluaran ditulis ke
outputs/bab4_recall/. Isi src/, cache_v3.3/, JSON utama, figures/, dan tables_skripsi/ tidak
diubah (diperiksa dengan sha256 sebelum dan sesudah, dicatat di manifest.json).

Entry point: python -m recall.run_bab4_recall [--only W1,W2,...] [--skip-rerun] [--folds 0,1]
"""
