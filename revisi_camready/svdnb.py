"""
svdnb.py
========
SVD tanpa suku bias (Surprise SVD, biased=False) untuk T-1, T-2, dan T-4.

MENGAPA PERLU PATCH (dalam proses ini saja, src/ tidak diubah)
  1. models.build_params mengambil `biased` dari config.FIXED_PARAMS["SVD"] (= True) dan
     cold_cell tidak meneruskan argumen biased. Patch: FIXED_PARAMS["SVD"] = {"biased": False}
     selama konteks `unbiased_svd()`.
  2. models.fold_in dan models.profile_scores untuk nama "SVD" SELALU menambahkan mu + b_u +
     b_i. Untuk SVD tanpa bias, prediksi Surprise adalah q_i . p_u saja, sehingga skor profil
     pengguna baru akan bergeser sebesar mu (sekitar 3,58). Patch: P["name"] = "SVDnb" dan
     fold-in ridge tanpa bias dan tanpa batasan non-negatif:
         z = p_bar + (X'X + lambda n I)^-1 X'(y - X p_bar),  skor = q_i . z
     (pada alpha = 0 hasilnya p_bar, yaitu profil Default, sama seperti model lain).
  predict_ratings, score_matrix, dan train_mae sudah benar untuk SVD tanpa bias (membaca
  atribut algo.biased), sehingga tidak dipatch.
"""
from __future__ import annotations

import contextlib

import numpy as np

from src import config as C
from src import models as MD

_ORIG = {}


def _extract_params(algo, trainset, params):
    P = _ORIG["extract_params"](algo, trainset, params)
    if P["name"] == "SVD" and not P["biased"]:
        P["name"] = "SVDnb"
    return P


def _fold_in(P, obs, alpha):
    if P["name"] != "SVDnb":
        return _ORIG["fold_in"](P, obs, alpha)
    pbar, lam = P["pu_mean"], P["lam"]
    if not obs or alpha <= 0:
        return pbar, 0.0
    idx = [i for i, _ in obs]
    X = P["qi"][idx]
    y = np.array([r for _, r in obs], float)
    A = X.T @ X + lam * len(idx) * np.eye(X.shape[1])
    z = pbar + np.linalg.solve(A, X.T @ (y - X @ pbar))
    return z, 0.0


def _profile_scores(P, p, bu, item_idx):
    if P["name"] != "SVDnb":
        return _ORIG["profile_scores"](P, p, bu, item_idx)
    return P["qi"][item_idx] @ p


@contextlib.contextmanager
def unbiased_svd():
    old_fixed = dict(C.FIXED_PARAMS["SVD"])
    _ORIG.update(extract_params=MD.extract_params, fold_in=MD.fold_in,
                 profile_scores=MD.profile_scores)
    C.FIXED_PARAMS["SVD"] = {"biased": False}
    MD.extract_params, MD.fold_in, MD.profile_scores = _extract_params, _fold_in, _profile_scores
    try:
        yield
    finally:
        C.FIXED_PARAMS["SVD"] = old_fixed
        MD.extract_params = _ORIG["extract_params"]
        MD.fold_in = _ORIG["fold_in"]
        MD.profile_scores = _ORIG["profile_scores"]


def self_test() -> dict:
    """Uji kecil patch fold-in: alpha = 0 -> p_bar; skor tanpa mu."""
    rng = np.random.default_rng(0)
    P = {"name": "SVDnb", "biased": False, "qi": rng.normal(size=(6, 3)),
         "pu_mean": rng.normal(size=3), "lam": 0.05, "mu": 3.58, "bi": np.zeros(6)}
    p0, b0 = _fold_in(P, [(4, 5.0), (5, 1.0)], 0)
    ok0 = bool(np.allclose(p0, P["pu_mean"]) and b0 == 0.0)
    s = _profile_scores(P, p0, b0, np.arange(6))
    ok1 = bool(np.allclose(s, P["qi"] @ P["pu_mean"]))
    p1, _ = _fold_in(P, [(4, 5.0), (5, 1.0)], 2)
    ok2 = bool(np.isfinite(p1).all() and not np.allclose(p1, P["pu_mean"]))
    return {"alpha0_is_default": ok0, "scores_without_mu": ok1, "foldin_finite": ok2,
            "all_ok": ok0 and ok1 and ok2}
