"""
common.py
=========
Fungsi bersama revisi camera-ready BTS-I2C 2026.

PRINSIP
    - Recall (R-1 sampai R-5) hanya MEMBACA outputs/cache_v3.3 dan tuning.json. Tidak ada
      model yang dilatih.
    - Pelatihan baru (T-1, T-2, T-4) hanya untuk SVD tanpa bias dan cek tuning per fold, dan
      hasilnya ditulis ke outputs/cache_revisi/ (BUKAN cache_v3.3), karena sidik nama berkas
      cache v3.3 (hp_hash) tidak memuat parameter `biased`, sehingga SVD tanpa bias dengan
      hyperparameter yang sama akan bertabrakan dengan sel SVD biased.
    - Inferensi mengikuti protokol paper: bootstrap pengguna gabungan (BBC-CV, bobot W yang
      sama dengan src/pooled.py: seed 777, jalur "warm", U = 6.040 pengguna terurut) dan uji t
      terkoreksi Nadeau-Bengio atas 5 estimasi fold (faktor 1/5 + 1/4, df = 4), Holm per
      keluarga. Tingkat bukti A = keduanya signifikan searah, B = gabungan saja.
    - Berkas terlindungi diperiksa (ukuran + mtime) sebelum dan sesudah running.
"""
from __future__ import annotations

import hashlib
import json
import os
import pickle
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path or sys.path[0] != str(ROOT):
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

import src  # noqa: E402
from src import config as C  # noqa: E402
from src import evaluation as EV  # noqa: E402
from src import stats_tools as S  # noqa: E402
from src.utils import to_py  # noqa: E402

if Path(src.__file__).resolve().parent != ROOT / "src":
    raise ImportError(f"src terbaca dari {src.__file__}, bukan {ROOT / 'src'}")

# --------------------------------------------------------------------------
# path
# --------------------------------------------------------------------------
CACHE = ROOT / "outputs" / "cache_v3.3"
OUT = ROOT / "outputs" / "revisi_camready"
CACHE_REV = ROOT / "outputs" / "cache_revisi"
MAIN_JSON = ROOT / "outputs" / "hasil_running_opsiC_v3.json"
PROTECTED = [ROOT / "src", CACHE, MAIN_JSON, ROOT / "outputs" / "bab4_recall",
             ROOT / "outputs" / "figures", ROOT / "outputs" / "tables_skripsi"]

POOLED_BOOT_SEED = 777          # sama dengan src/pooled.py
FOLDS = list(C.SEEDS)
GAPS = list(C.GAP_METRICS)       # gap_gender, gap_age_ref, gap_occ
PER_USER_METRICS = ["mae"] + GAPS
MAE_TOL = 0.005                  # toleransi MAE paper (non-inferioritas / kesetaraan MAE)
EQ_FRAC = 0.10                   # delta kesetaraan = 10% gap alpha = 0 yang lebih kecil

QUICK = os.environ.get("REVISI_QUICK", "0") == "1"
if QUICK:                        # hanya untuk menguji alur; hasil TIDAK untuk dilaporkan
    OUT = ROOT / "outputs" / "revisi_camready_quick"
    CACHE_REV = ROOT / "outputs" / "cache_revisi_quick"

if C.QUICK_MODE:
    raise RuntimeError("config.QUICK_MODE harus False")
if Path(C.CACHE_DIR).resolve() != CACHE.resolve():
    raise RuntimeError(f"C.CACHE_DIR = {C.CACHE_DIR}, bukan {CACHE} (cek env OPSI_CACHE_DIR)")

# --------------------------------------------------------------------------
# log dan masalah
# --------------------------------------------------------------------------
ISSUES: list = []
_LOG: list = []


def log(msg: str) -> None:
    try:
        print(msg, flush=True)
    except UnicodeEncodeError:
        print(msg.encode("ascii", "replace").decode(), flush=True)
    _LOG.append(msg)


def issue(work: str, msg: str) -> None:
    ISSUES.append({"work": work, "message": msg})
    log(f"[MASALAH {work}] {msg}")


def flush_log(name: str = "run.log") -> None:
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    with open(OUT / "logs" / name, "a", encoding="utf-8") as fh:
        fh.write("\n".join(_LOG) + "\n")
    _LOG.clear()


# --------------------------------------------------------------------------
# penulisan
# --------------------------------------------------------------------------
def write_json(rel: str, obj) -> Path:
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(to_py(obj), fh, indent=1, ensure_ascii=False, sort_keys=False)
    tmp.replace(p)
    return p


def write_csv(rel: str, df: pd.DataFrame) -> Path:
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, float_format="%.6f")
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_protected() -> dict:
    """Sidik ringan (ukuran, mtime_ns) semua berkas terlindungi."""
    snap = {}
    for base in PROTECTED:
        if not base.exists():
            continue
        files = [base] if base.is_file() else [f for f in base.rglob("*") if f.is_file()
                                                 and "__pycache__" not in f.parts]
        for f in files:
            st = f.stat()
            snap[str(f.relative_to(ROOT))] = (st.st_size, st.st_mtime_ns)
    return snap


def environment() -> dict:
    out = {"python": sys.version.split()[0], "platform": platform.platform(),
           "numpy": np.__version__, "pandas": pd.__version__}
    import scipy
    out["scipy"] = scipy.__version__
    try:
        import surprise
        out["scikit_surprise"] = surprise.__version__
    except Exception:   # recall tidak butuh Surprise
        out["scikit_surprise"] = None
    out["quick"] = QUICK
    return out


# --------------------------------------------------------------------------
# data dan tuning
# --------------------------------------------------------------------------
_MEM: dict = {}


def load_data():
    if "data" not in _MEM:
        from src import data as D
        _MEM["data"] = D.load_movielens()
    return _MEM["data"]


def users_lab() -> pd.DataFrame:
    if "lab" not in _MEM:
        _, users, _ = load_data()
        _MEM["lab"] = users.set_index("userId")[["gender", "age_group", "occ_group"]]
    return _MEM["lab"]


def load_tuning() -> dict:
    if "tuning" not in _MEM:
        _MEM["tuning"] = json.load(open(CACHE / "tuning.json", encoding="utf-8"))
    return _MEM["tuning"]


def ksel() -> dict:
    return {m: int(v) for m, v in load_tuning()["k_selected"].items()}


def hp_for(model: str, k: int) -> dict:
    if model == "SVDnb":
        return svdnb_hp()
    from src import tuning as T
    return T.hp_for(load_tuning(), model, k)


def hp_hash(hp: dict) -> str:
    return hashlib.sha1(json.dumps(hp, sort_keys=True).encode()).hexdigest()[:8]


SVDNB_TUNING = "T1_tuning_svdnb.json"


def svdnb_hp() -> dict:
    p = OUT / "T1" / SVDNB_TUNING
    if not p.exists():
        raise FileNotFoundError(f"{p} belum ada: jalankan T-1 dulu")
    return dict(json.load(open(p, encoding="utf-8"))["best"]["hp"])


def svdnb_k() -> int:
    p = OUT / "T1" / SVDNB_TUNING
    return int(json.load(open(p, encoding="utf-8"))["k"])


# --------------------------------------------------------------------------
# sel cache
# --------------------------------------------------------------------------
def cell_path(path: str, model: str, k: int, a: int, seed: int, enc: str = "full",
              variant: str | None = None) -> Path:
    if model == "SVDnb":
        hp = {**svdnb_hp(), "biased": False}
        return CACHE_REV / f"{path}__SVDnb__k{k}__a{a}__s{seed}__{enc}__h{hp_hash(hp)}.pkl"
    name = f"{path}__{model}__k{k}__a{a}__s{seed}__{enc}"
    if variant:
        name += f"__{variant}"
    return CACHE / f"{name}__h{hp_hash(hp_for(model, k))}.pkl"


def load_pkl(p: Path):
    key = ("pkl", str(p))
    if key not in _MEM:
        with open(p, "rb") as fh:
            _MEM[key] = pickle.load(fh)
    return _MEM[key]


def baseline(seed: int) -> dict:
    return load_pkl(CACHE / f"baseline__s{seed}.pkl")


def fold_unit(path, model, k, a, seed, enc="full", variant=None, scenario=None):
    """Satu sel satu fold -> {"point", "reps", "per_user", "extra"} atau None bila tidak ada.
    model = "baseline" membaca baseline__s{seed}.pkl. Untuk cold, scenario default:
    'default' bila a = 0, skenario utama (gender_age_occ) bila a > 0."""
    if model == "baseline":
        b = baseline(seed)[path]
        return {"point": b["point"], "reps": b["reps"], "per_user": b["extra"]["per_user"],
                "extra": b.get("extra", {})}
    p = cell_path(path, model, k, a, seed, enc, variant)
    if not p.exists():
        return None
    o = load_pkl(p)
    if o.get("failed"):
        return None
    if path == "warm":
        u = {"point": o["point"], "reps": o["reps"], "per_user": o["extra"].get("per_user"),
             "extra": o["extra"]}
    else:
        sc = scenario or ("default" if a == 0 else C.COLD_PRIMARY_SCENARIO)
        s = o["scenarios"].get(sc)
        if s is None:
            return None
        u = {"point": s["point"], "reps": s["reps"], "per_user": s["extra"].get("per_user"),
             "extra": {**s["extra"], "meta": o.get("meta", {})}}
    if u["point"].get("diverged"):
        issue("cell", f"sel divergen: {p.name}")
        return None
    return u


def spec(path, model, k=None, a=0, enc="full", variant=None, scenario=None) -> dict:
    """Spesifikasi konfigurasi. k None = k terpilih (SVDnb: k T-1; baseline: tidak dipakai)."""
    if k is None and model in ("SVD", "NMF"):
        k = ksel()[model]
    if k is None and model == "SVDnb":
        k = svdnb_k()
    return dict(path=path, model=model, k=k, a=a, enc=enc, variant=variant, scenario=scenario)


def label(sp: dict) -> str:
    if sp["model"] == "baseline":
        return f"{sp['path']}|baseline"
    s = f"{sp['path']}|{sp['model']}|k{sp['k']}|a{sp['a']}|{sp['enc']}"
    if sp.get("variant"):
        s += f"|{sp['variant']}"
    if sp.get("scenario"):
        s += f"|{sp['scenario']}"
    return s


def units_of(sp: dict, seed: int):
    return fold_unit(sp["path"], sp["model"], sp["k"], sp["a"], seed, sp["enc"],
                     sp["variant"], sp["scenario"])


def folds_of(sp: dict) -> dict:
    out = {}
    for f in FOLDS:
        u = units_of(sp, f)
        if u is not None:
            out[f] = u
    return out


# --------------------------------------------------------------------------
# inferensi gabungan (BBC-CV)
# --------------------------------------------------------------------------
class Pool:
    """Bobot bootstrap gabungan yang identik dengan src/pooled.py."""

    def __init__(self):
        self.units = {p: {f: np.asarray(baseline(f)[p]["extra"]["per_user"]["units"])
                          for f in FOLDS} for p in ["warm", "cold"]}
        allu = np.sort(np.unique(np.concatenate(
            list(self.units["warm"].values()) + list(self.units["cold"].values()))))
        self.U = len(allu)
        self.idx = {u: i for i, u in enumerate(allu)}
        self.lab = users_lab().reindex(allu)
        if self.lab.isna().any().any():
            raise ValueError("label pengguna tidak lengkap")
        t = time.time()
        self.W = S.boot_weights(self.U, POOLED_BOOT_SEED, "warm")
        log(f"  bobot bootstrap gabungan: {self.W.shape} ({time.time() - t:.0f} dtk)")
        self.cache = {}

    def pooled(self, sp: dict):
        """(point, reps) MAE dan tiga gap untuk konfigurasi sp, atau None bila fold kurang."""
        key = label(sp)
        if key in self.cache:
            return self.cache[key]
        fu = folds_of(sp)
        if set(fu) != set(FOLDS) or any(u["per_user"] is None for u in fu.values()):
            self.cache[key] = None
            return None
        AE, N, seen = np.zeros(self.U), np.zeros(self.U), np.zeros(self.U, int)
        for f, u in fu.items():
            pos = np.array([self.idx[x] for x in self.units[sp["path"]][f]])
            ae = np.asarray(u["per_user"]["ae"], float)
            n = np.asarray(u["per_user"]["n"], float)
            if len(pos) != len(ae):
                raise ValueError(f"panjang per_user tidak cocok: {key} fold {f}")
            AE[pos] += ae
            N[pos] += n
            seen[pos] += 1
        if sp["path"] == "cold" and (seen > 1).any():
            raise ValueError(f"pengguna cold muncul >1 fold: {key}")
        res = self._metrics(AE, N)
        self.cache[key] = res
        return res

    def _metrics(self, AE, N):
        W, lab = self.W, self.lab
        ones = N > 0
        point = {"mae": float(AE.sum() / N.sum())}
        reps = {"mae": S.group_ratio(W, AE, N, ones)}
        gm_p, gm_r = {}, {}
        for attr in C.SENSITIVE_ATTRS:
            a = lab[attr].astype(str).to_numpy()
            gm_p[attr], gm_r[attr] = {}, {}
            for g in pd.unique(a):
                m = (a == g) & ones
                if m.sum() == 0:
                    continue
                gm_p[attr][g] = float(AE[m].sum() / N[m].sum())
                gm_r[attr][g] = S.group_ratio(W, AE, N, m)
        gp, ap, op = (float(np.ravel(x)[0]) for x in EV._gaps(gm_p))
        gr, ar, orr = EV._gaps(gm_r)
        point.update(gap_gender=gp, gap_age_ref=ap, gap_occ=op)
        reps.update(gap_gender=np.asarray(gr), gap_age_ref=np.asarray(ar), gap_occ=np.asarray(orr))
        point["group_mae"] = gm_p
        return point, reps


_POOL = None


def pool() -> Pool:
    global _POOL
    if _POOL is None:
        _POOL = Pool()
    return _POOL


# --------------------------------------------------------------------------
# uji
# --------------------------------------------------------------------------
def nadeau_bengio(v) -> dict | None:
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if v.size < 3 or v.std(ddof=1) == 0:
        return None
    J = v.size
    se = np.sqrt((1 / J + 1 / (C.N_FOLDS - 1)) * v.var(ddof=1))
    t = v.mean() / se
    h = stats.t.ppf(0.975, J - 1) * se
    return {"mean": float(v.mean()), "t": float(t), "p": float(2 * stats.t.sf(abs(t), J - 1)),
            "ci95": [float(v.mean() - h), float(v.mean() + h)], "n_folds": int(J)}


def _fold_diff(ua, ub, metric):
    ra, rb = ua["reps"].get(metric), ub["reps"].get(metric)
    if ra is not None and rb is not None and len(ra) == len(rb):
        d = np.asarray(ra, float) - np.asarray(rb, float)
        d = d[np.isfinite(d)]
        if d.size >= 10:
            return float(d.mean()), d
    pa, pb = ua["point"].get(metric), ub["point"].get(metric)
    if pa is None or pb is None or not np.isfinite(pa) or not np.isfinite(pb):
        return None, None
    return float(pa - pb), None


def compare(sa: dict, sb: dict, metric: str, fold_boot: bool = False) -> dict:
    """Selisih sa - sb untuk satu metrik.
    - pooled  : bootstrap gabungan (hanya MAE dan gap; perlu per_user di kedua sisi)
    - nb      : Nadeau-Bengio atas 5 selisih fold (rata-rata replikat bila ada, jika tidak titik)
    - fold_boot=True: juga p bootstrap per fold (dipakai untuk amp_gender seperti catatan b
      Tabel II)."""
    out = {"a": label(sa), "b": label(sb), "metric": metric}
    fa, fb = folds_of(sa), folds_of(sb)
    common = sorted(set(fa) & set(fb))
    out["folds_available"] = common
    if len(common) < len(FOLDS):
        out["missing"] = True
        issue("compare", f"fold tidak lengkap untuk {out['a']} vs {out['b']} ({metric}): {common}")
    diffs, per_fold = [], {}
    for f in common:
        d, reps = _fold_diff(fa[f], fb[f], metric)
        diffs.append(d)
        row = {"diff": d, "a": fa[f]["point"].get(metric), "b": fb[f]["point"].get(metric)}
        if fold_boot and reps is not None:
            row["ci95"] = S.ci(reps)
            row["p"] = S.p_boot(reps)
        per_fold[f] = row
    out["per_fold"] = per_fold
    out["fold_mean_a"] = _mean([fa[f]["point"].get(metric) for f in common])
    out["fold_mean_b"] = _mean([fb[f]["point"].get(metric) for f in common])
    out["nb"] = nadeau_bengio(diffs) if len(common) == len(FOLDS) else None
    out["pooled"] = None
    if metric in PER_USER_METRICS and not out.get("missing"):
        pa, pb = pool().pooled(sa), pool().pooled(sb)
        if pa and pb:
            d = pa[1][metric] - pb[1][metric]
            out["pooled"] = {"a": pa[0][metric], "b": pb[0][metric],
                             "est": pa[0][metric] - pb[0][metric],
                             "ci95": S.ci(d), "p": S.p_boot(d)}
    return out


def _mean(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.mean(v)) if v else None


def finalize(tests: dict, family: str) -> dict:
    """Holm terpisah untuk p gabungan dan p Nadeau-Bengio dalam satu keluarga, lalu tingkat
    bukti. A = gabungan dan NB signifikan searah; B = gabungan saja; NB-saja = metrik tanpa
    data per pengguna (RMSE, P@10, A(alpha)) yang signifikan pada NB; C = hanya NB signifikan
    padahal gabungan tersedia; '-' = tidak signifikan."""
    pp = S.holm({k: (v["pooled"] or {}).get("p") for k, v in tests.items()})
    pn = S.holm({k: (v["nb"] or {}).get("p") for k, v in tests.items()})
    for k, v in tests.items():
        v["family"] = family
        v["p_holm_pooled"], v["p_holm_nb"] = pp[k], pn[k]
        sp_ = pp[k] is not None and pp[k] < C.SIG_LEVEL
        sn = pn[k] is not None and pn[k] < C.SIG_LEVEL
        dp = np.sign(v["pooled"]["est"]) if v["pooled"] else 0
        dn = np.sign(v["nb"]["mean"]) if v["nb"] else 0
        if v["pooled"] is None:
            v["grade"] = "NB-saja signifikan" if sn else "-"
        elif sp_ and sn and dp == dn:
            v["grade"] = "A"
        elif sp_ and sn:
            v["grade"] = "bertentangan"
        elif sp_:
            v["grade"] = "B"
        elif sn:
            v["grade"] = "C"
        else:
            v["grade"] = "-"
    return {"family": family, "n_tests": len(tests), "tests": tests}


def equivalence(test: dict, delta: float) -> dict:
    ci = (test.get("nb") or {}).get("ci95")
    if not ci or delta is None:
        return {"delta": delta, "equivalent": None}
    return {"delta": float(delta), "equivalent": bool(-delta < ci[0] and ci[1] < delta),
            "ci95_nb": ci}


def gap_delta(sa: dict, sb: dict, metric: str) -> float | None:
    """delta kesetaraan = 10% dari gap gabungan yang lebih kecil (MAE: 0,005)."""
    if metric == "mae":
        return MAE_TOL
    pa, pb = pool().pooled(sa), pool().pooled(sb)
    if not (pa and pb):
        return None
    return EQ_FRAC * min(pa[0][metric], pb[0][metric])


def table_row(t: dict) -> dict:
    nb, po = t.get("nb") or {}, t.get("pooled") or {}
    return {"family": t.get("family"), "a": t["a"], "b": t["b"], "metric": t["metric"],
            "pooled_a": po.get("a"), "pooled_b": po.get("b"), "pooled_est": po.get("est"),
            "pooled_ci_lo": (po.get("ci95") or [None, None])[0],
            "pooled_ci_hi": (po.get("ci95") or [None, None])[1],
            "p_holm_pooled": t.get("p_holm_pooled"), "nb_mean": nb.get("mean"),
            "nb_ci_lo": (nb.get("ci95") or [None, None])[0],
            "nb_ci_hi": (nb.get("ci95") or [None, None])[1],
            "p_holm_nb": t.get("p_holm_nb"), "grade": t.get("grade"),
            "equiv_delta": (t.get("equivalence") or {}).get("delta"),
            "equivalent": (t.get("equivalence") or {}).get("equivalent")}
