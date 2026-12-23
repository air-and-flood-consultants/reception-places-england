"""Load the published tables."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd


@lru_cache(maxsize=1)
def folder() -> Path:
    here = Path(__file__).resolve()
    for d in (here.parent / "data", here.parents[2] / "data"):
        if (d / "schools.csv.gz").exists():
            return d
    raise FileNotFoundError("the data folder is missing; run scripts/build_data.py")


@lru_cache(maxsize=1)
def schools() -> pd.DataFrame:
    """Every school with a reception in any January since 2012, with its forecast where there is one."""
    kinds = {"urn": int, "before": str, "name": str, "council": str, "region": str, "postcode": str, "status": str, "closed": str}
    s = pd.read_csv(folder() / "schools.csv.gz", dtype=kinds, keep_default_na=True, low_memory=False)
    return s.merge(pd.read_csv(folder() / "forecasts.csv.gz"), on="urn", how="left", validate="one_to_one")


@lru_cache(maxsize=1)
def how_good() -> dict:
    """The errors of past forecasts, by size of school. Written by scripts/evaluate.py."""
    return json.loads((folder() / "how_good.json").read_text())


@lru_cache(maxsize=1)
def _england() -> np.ndarray:
    return np.load(folder() / "england.npz")["england"]


def in_england(e: float, n: float) -> bool:
    """Whether a point is in England, to the nearest 250 m."""
    if not (np.isfinite(e) and np.isfinite(n)) or min(e, n) < 0:
        return False
    row, col = int(n // 250), int(e // 250)
    grid = _england()
    return row < grid.shape[0] and col < grid.shape[1] and bool(grid[row, col])
