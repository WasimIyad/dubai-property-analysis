"""Load DLD transaction files, or a synthetic sample when no real file exists yet."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

# The columns the notebooks rely on.
REQUIRED = [
    "TRANSACTION_NUMBER", "INSTANCE_DATE", "GROUP_EN", "IS_OFFPLAN_EN",
    "AREA_EN", "PROP_TYPE_EN", "PROP_SB_TYPE_EN", "TRANS_VALUE", "ACTUAL_AREA", "ROOMS_EN",
]


def load_transactions(verbose=True):
    """Return every CSV in data/raw as one table. Falls back to synthetic data."""
    files = sorted(RAW_DIR.glob("*.csv"))
    if not files:
        if verbose:
            print("No CSV in data/raw: using SYNTHETIC data. Do not report these numbers as findings.")
        return make_sample()

    df = pd.concat((pd.read_csv(f, low_memory=False) for f in files), ignore_index=True)
    df.columns = df.columns.str.strip().str.upper()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns {missing}. The file has: {list(df.columns)}")
    if verbose:
        print(f"Loaded {len(df):,} real rows from {len(files)} file(s).")
    return df


def make_sample(n=6000, seed=42):
    """Invented rows that imitate the shape and the mess of a transactions export."""
    rng = np.random.default_rng(seed)
    areas = np.array([f"Sample Area {i:02d}" for i in range(1, 13)])
    base = rng.uniform(9_000, 28_000, len(areas))      # AED per square metre
    drift = rng.uniform(-0.05, 0.20, len(areas))       # change over the year

    area = rng.integers(0, len(areas), n)
    day = rng.integers(0, 357, n)
    offplan = rng.random(n) < 0.55
    sqm = rng.lognormal(np.log(90), 0.45, n).round(2)
    ppsqm = base[area] * (1 + drift[area] * day / 357) * np.where(offplan, 1.12, 1.0)
    ppsqm *= rng.lognormal(0, 0.18, n)

    villa = rng.random(n) < 0.12
    sqm = np.where(villa, sqm * 2.8, sqm).round(2)
    rooms = np.select([sqm < 50, sqm < 85, sqm < 130, sqm < 200],
                      ["Studio", "1 B/R", "2 B/R", "3 B/R"], "4 B/R")

    df = pd.DataFrame({
        "TRANSACTION_NUMBER": [f"S-{i:06d}" for i in range(n)],
        "INSTANCE_DATE": (pd.Timestamp("2026-01-01") + pd.to_timedelta(day, "D")).strftime("%Y-%m-%d 10:00:00"),
        "GROUP_EN": rng.choice(["Sales", "Mortgage", "Gifts"], n, p=[0.75, 0.2, 0.05]),
        "IS_OFFPLAN_EN": np.where(offplan, "Off-Plan", "Ready"),
        "AREA_EN": areas[area],
        "PROP_TYPE_EN": np.where(villa, "Building", "Unit"),
        "PROP_SB_TYPE_EN": np.where(villa, "Villa", rng.choice(["Flat", "Office"], n, p=[0.9, 0.1])),
        "TRANS_VALUE": (ppsqm * sqm).round(0),
        "ACTUAL_AREA": sqm,
        "ROOMS_EN": rooms,
    })

    # Deliberate mess for the cleaning exercises.
    df.loc[::7, "AREA_EN"] = df.loc[::7, "AREA_EN"].str.upper()
    df.loc[rng.choice(n, 60, replace=False), "TRANS_VALUE"] = 0
    df.loc[rng.choice(n, 40, replace=False), "ACTUAL_AREA"] = np.nan
    df.loc[rng.choice(n, 20, replace=False), "TRANS_VALUE"] *= 40
    df.loc[1:49:2, ["TRANSACTION_NUMBER", "TRANS_VALUE"]] = df.loc[0:48:2, ["TRANSACTION_NUMBER", "TRANS_VALUE"]].to_numpy()
    return pd.concat([df, df.sample(80, random_state=seed)], ignore_index=True)
