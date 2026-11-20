import argparse
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from ML_model.src.custom.features_custom import safe_extract, FEATURE_NAMES

IN_DIR = Path("ML_model/data/processed/sets")
OUT_DIR = Path("ML_model/data/processed/features_custom")


def build(name, limit=None):
    df = pd.read_csv(IN_DIR / f"{name}.csv")
    if limit:
        df = df.head(limit)

    with Pool() as pool:
        rows = pool.map(safe_extract, df["URL"].tolist(), chunksize=500)

    ok = np.array([r is not None for r in rows])
    print(f"{name}: {len(df)} rows, {(~ok).sum()} failed")

    feats = pd.DataFrame([r for r in rows if r is not None], columns=FEATURE_NAMES)
    feats.insert(0, "URL", df.loc[ok, "URL"].values)
    feats["label"] = df.loc[ok, "label"].values

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    feats.to_csv(OUT_DIR / f"{name}.csv", index=False)


if __name__ == "__main__":  # required on Windows with multiprocessing
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    for s in ["train", "validation", "test"]:
        build(s, args.limit)