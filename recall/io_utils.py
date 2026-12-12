"""
io_utils.py
===========
Fungsi bantu recall Bab 4: path, pemuatan JSON utama dan cache baseline, penulisan JSON/CSV
yang deterministik, sha256, log, uji t terkoreksi Nadeau-Bengio (memakai ulang
src.analysis._nadeau_bengio), dan pencatat masalah untuk README.
"""
from __future__ import annotations

import hashlib
import json
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path or sys.path[0] != str(ROOT):
    # Batasan PRD 7: src yang dipakai harus OpsiC-v3/src, bukan kaggle_run-py-v3/src
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

import src  # noqa: E402
from src import config as C  # noqa: E402
from src.utils import to_py  # noqa: E402

if Path(src.__file__).resolve().parent != ROOT / "src":
    raise ImportError(f"src terbaca dari {src.__file__}, bukan {ROOT / 'src'}")

OUT = ROOT / "outputs" / "bab4_recall"
MAIN_JSON = ROOT / "outputs" / "hasil_running_opsiC_v3.json"
CACHE = ROOT / "outputs" / "cache_v3.3"
DIRS = {
    "W1": OUT / "01_pergroup",
    "W2": OUT / "02_dp_test",
    "W3": OUT / "03_baseline_rerun",
    "W4": OUT / "04_kombinasi",
    "W5": OUT / "05_verifikasi_bab4",
    "logs": OUT / "logs",
}
PROTECTED = [ROOT / "src", CACHE, MAIN_JSON, ROOT / "outputs" / "figures",
             ROOT / "outputs" / "tables_skripsi"]

LEVEL_SCENARIOS = {1: ["gender", "age", "occ"], 2: ["gender_age", "gender_occ", "age_occ"],
                   3: ["gender_age_occ"]}
SCEN_LEVEL = {s: lv for lv, ss in LEVEL_SCENARIOS.items() for s in ss}

_CACHE: dict = {}
ISSUES: list = []          # masalah yang dicatat ke README (butir PRD 2.6)
_LOG_LINES: list = []


# --------------------------------------------------------------------------
# log dan masalah
# --------------------------------------------------------------------------
def log(msg: str) -> None:
    try:
        print(msg, flush=True)
    except UnicodeEncodeError:   # konsol Windows cp1252
        print(msg.encode("ascii", "replace").decode(), flush=True)
    _LOG_LINES.append(msg)


def issue(work: str, msg: str) -> None:
    ISSUES.append({"work": work, "message": msg})
    log(f"[MASALAH {work}] {msg}")


def flush_log() -> None:
    DIRS["logs"].mkdir(parents=True, exist_ok=True)
    (DIRS["logs"] / "run.log").write_text("\n".join(_LOG_LINES) + "\n", encoding="utf-8")


def reset_state() -> None:
    ISSUES.clear()
    _LOG_LINES.clear()


# --------------------------------------------------------------------------
# berkas
# --------------------------------------------------------------------------
def ensure_dirs() -> None:
    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)
    (DIRS["W4"] / "figures").mkdir(parents=True, exist_ok=True)
    (DIRS["W4"] / "tables").mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hashes(paths=PROTECTED) -> dict:
    out = {}
    for p in paths:
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file()
                                               and "__pycache__" not in x.parts)
        for f in files:
            out[f.relative_to(ROOT).as_posix()] = sha256(f)
    return out


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(to_py(obj), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def read_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, lineterminator="\n", encoding="utf-8")


# --------------------------------------------------------------------------
# data sumber
# --------------------------------------------------------------------------
def main_json() -> dict:
    if "json" not in _CACHE:
        _CACHE["json"] = read_json(MAIN_JSON)
        _CACHE["json_sha256"] = sha256(MAIN_JSON)
    return _CACHE["json"]


def main_json_sha() -> str:
    main_json()
    return _CACHE["json_sha256"]


def analysis() -> dict:
    return main_json()["analysis"]


def k_selected() -> dict:
    return {m: int(v) for m, v in analysis()["k_selected"].items()}


def table() -> pd.DataFrame:
    if "table" not in _CACHE:
        _CACHE["table"] = pd.DataFrame(analysis()["table"])
    return _CACHE["table"]


def aggregate() -> pd.DataFrame:
    if "agg" not in _CACHE:
        _CACHE["agg"] = pd.DataFrame(analysis()["aggregate"])
    return _CACHE["agg"]


def cache_baseline(fold: int) -> dict:
    key = f"bl{fold}"
    if key not in _CACHE:
        with open(CACHE / f"baseline__s{fold}.pkl", "rb") as fh:
            _CACHE[key] = pickle.load(fh)
    return _CACHE[key]


def w3_fold_file(fold: int) -> Path:
    return DIRS["W3"] / f"baseline_full_fold{fold}.json"


def w3_results(require_pass: bool = True) -> dict | None:
    """Hasil W3 per fold {fold: {"warm": point, "cold": point}} bila semua fold ada dan (bila
    require_pass) pemeriksaan kewarasan lulus seluruhnya. None bila tidak memenuhi."""
    files = {f: w3_fold_file(f) for f in C.SEEDS}
    if not all(p.exists() for p in files.values()):
        return None
    if require_pass:
        chk = DIRS["W3"] / "baseline_rerun_check.csv"
        if not chk.exists():
            return None
        df = pd.read_csv(chk)
        if df.empty or not df["pass"].astype(bool).all() or set(df.fold) != set(C.SEEDS):
            return None
    return {f: read_json(p) for f, p in files.items()}


# --------------------------------------------------------------------------
# statistik
# --------------------------------------------------------------------------
def nb_ci(values, level: float = 0.95) -> dict:
    """Rata-rata, SD, dan IK 95% Nadeau-Bengio: mean +/- t(0,975; J-1) x sqrt((1/J + 1/(K-1)) x
    var(ddof=1)), K = jumlah fold (5), J = jumlah nilai. Faktor sama dengan _nadeau_bengio."""
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    out = {"n": int(v.size), "mean": float(v.mean()) if v.size else None,
           "sd": float(v.std(ddof=1)) if v.size > 1 else None,
           "ci95_nb": [None, None], "t": None, "p": None}
    if v.size >= 2:
        J = v.size
        se = np.sqrt((1 / J + 1 / (C.N_FOLDS - 1)) * v.var(ddof=1))
        q = stats.t.ppf(0.5 + level / 2, J - 1)
        out["ci95_nb"] = [float(v.mean() - q * se), float(v.mean() + q * se)]
        if se > 0:
            out["t"] = float(v.mean() / se)
            out["p"] = float(2 * stats.t.sf(abs(out["t"]), J - 1))
    return out


def fnum(x, nd: int = 4, sign: bool = False) -> str:
    """Angka berformat Indonesia (koma desimal)."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace("-", "−").replace(".", ",")


def fci(ci, nd: int = 4) -> str:
    if not ci or ci[0] is None:
        return "[n/a]"
    return f"[{fnum(ci[0], nd)}; {fnum(ci[1], nd)}]"


def environment() -> dict:
    import platform
    import matplotlib
    import scipy
    import surprise
    return {"python": platform.python_version(), "python_executable": sys.executable,
            "platform": platform.platform(), "numpy": np.__version__, "pandas": pd.__version__,
            "scipy": scipy.__version__, "scikit_surprise": surprise.__version__,
            "matplotlib": matplotlib.__version__}
