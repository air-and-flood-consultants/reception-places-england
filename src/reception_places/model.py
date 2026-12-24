"""What is known about a school on the day a forecast is made, the simple methods, and the model.

A forecast "from" January ``o`` for January ``o + h`` is dated 31 December of year ``o``. It may use the school counts of January ``o`` and
earlier, which come out each June, and births to 30 June of ``o - 2`` and earlier, which were published by then in every year tested.
Children in reception in January ``y`` were born from September ``y - 6`` to August ``y - 5``. Births in the year to June ``y - 5`` cover ten of
those twelve months.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

FIRST, LAST = 2012, 2026
HORIZONS = (1, 2, 3)
SIMPLE = {
    "last": "Last year's intake again",
    "trend": "The school's own three-year trend",
    "last_births": "Last year's intake, moved by births nearby",
    "mean3": "Average of the last three intakes",
    "mean3_births": "Average of the last three intakes, moved by births nearby",
    "half_half": "Half last year's intake, half the average of the last three",
    "mean3_half_births": "Average of the last three intakes, moved by half the change in births nearby",
    "middle": "Average of the last three intakes, moved as schools like it moved before",
}
FEATURES = [
    "level", "r0", "r1", "r2", "r3", "r4", "top5", "nursery0", "nursery1", "births_near", "births_wide", "births_step", "births_per_child",
    "around_change", "around_share", "around_room", "council_change", "council_births", "classes", "faith",
]


def _ratio(a, b, lo=0.25, hi=4.0):
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.clip(np.where(b > 0, a / b, np.nan), lo, hi)


class Past:
    """The published tables as arrays, and the schools around each school."""

    def __init__(self, schools: pd.DataFrame, births: pd.DataFrame, neighbours: int = 25):
        from scipy.spatial import cKDTree

        assert (schools.urn.to_numpy() == births.urn.to_numpy()).all()
        years = range(FIRST, LAST + 1)
        self.schools = schools.reset_index(drop=True)
        count = schools[[f"r{y}" for y in years]].to_numpy(float)
        self.none = count == 0  # in the count with no child in reception: no forecast is made from such a year, and none is scored on it
        self.intake = np.where(self.none, np.nan, count)
        self.nursery = schools[[f"k{y}" for y in years]].to_numpy(float)
        self.first_birth = min(int(c[4:]) for c in births if c.startswith("near") and c[4:].isdigit())
        n = sum(1 for c in births if c.startswith("near") and c[4:].isdigit())
        self.near = births[[f"near{self.first_birth + i}" for i in range(n)]].to_numpy(float)
        self.wide = births[[f"wide{self.first_birth + i}" for i in range(n)]].to_numpy(float)
        self.council = pd.factorize(schools.council)[0]
        at = schools[["e", "n"]].to_numpy(float)
        d, self.around = cKDTree(at).query(at, k=neighbours + 1)
        w = np.exp(-0.5 * (d / births.near_m.to_numpy(float)[:, None]) ** 2)
        w[self.around == np.arange(len(at))[:, None]] = 0
        self.weight = w

    def y(self, year):
        return self.intake[:, year - FIRST] if FIRST <= year <= LAST else np.full(len(self.intake), np.nan)

    def born(self, table, year):
        """Births near each school that match the reception of January ``year``."""
        return table[:, year - 5 - self.first_birth]

    def _around(self, v):
        return (self.weight * np.nan_to_num(v)[self.around]).sum(axis=1)

    def _by_council(self, v):
        return np.bincount(self.council, np.nan_to_num(v), self.council.max() + 1)[self.council]

    def rows(self, o: int, h: int) -> pd.DataFrame:
        """One row for each school that can be forecast from January ``o``: it had a reception then and in the two years before."""
        y = [self.y(o - i) for i in range(5)]
        level = (y[0] + y[1] + y[2]) / 3
        base = np.mean([self.born(self.near, o - i) for i in range(3)], axis=0)
        base_wide = np.mean([self.born(self.wide, o - i) for i in range(3)], axis=0)
        then = self.born(self.near, o + h)
        d = pd.DataFrame({"i": np.arange(len(level)), "level": level, "now": y[0], "back2": y[2]})
        for i in range(5):
            d[f"r{i}"] = _ratio(y[i], level)
        d["top5"] = _ratio(np.nanmax(np.vstack([np.nan_to_num(v) for v in y]), axis=0), level)
        for i in range(2):
            v = self.nursery[:, o - i - FIRST]
            d[f"nursery{i}"] = np.where(np.nan_to_num(v) > 0, _ratio(v, level), np.nan)
        d["births_near"] = _ratio(then, base)
        d["births_wide"] = _ratio(self.born(self.wide, o + h), base_wide)
        d["births_step"] = _ratio(self.born(self.wide, o + h), self.born(self.wide, o))
        d["births_per_child"] = _ratio(then, level, 0.1, 40)
        a = [self._around(self.y(o - i)) for i in range(5)]
        d["around_change"] = _ratio(a[0], a[2])
        d["around_share"] = _ratio(a[0] + y[0], self.born(self.near, o), 0.05, 20)
        d["around_room"] = _ratio(a[0], np.max(a, axis=0), 0, 1)
        c = [self._by_council(self.y(o - i)) for i in (0, 2)]
        d["council_change"] = _ratio(c[0], c[1])
        d["council_births"] = _ratio(self._by_council(self.born(self.wide, o + h)), self._by_council(base_wide))
        d["classes"] = level / 30 - np.round(level / 30)
        d["faith"] = self.schools.faith.to_numpy(float)
        d["council"] = self.council
        d["actual"] = self.y(o + h) if o + h <= LAST else np.nan
        return d[np.isfinite(level)].reset_index(drop=True)


def simple(d: pd.DataFrame, h: int) -> dict:
    """Every simple method except "middle", which is the middle of ``Ranges``."""
    return {
        "last": d.now.to_numpy(),
        "trend": np.maximum(d.now + h * (d.now - d.back2) / 2, 0).to_numpy(),
        "last_births": (d.now * d.births_step).to_numpy(),
        "mean3": d.level.to_numpy(),
        "mean3_births": (d.level * d.births_wide).to_numpy(),
        "half_half": ((d.now + d.level) / 2).to_numpy(),
        "mean3_half_births": (d.level * (1 + d.births_wide) / 2).to_numpy(),
    }


SIZES = (12, 20, 28, 40, 55, 70)
WAY = (0.93, 1.07)
BORN = (0.92, 1.0)
LEAST, RECENT = 50, 2
GROUPS = (("size", "way", "born"), ("size", "way"), ("size",))


class Ranges:
    """The likely range and its middle: what became of earlier schools like this one.

    A school is put with earlier ones of about the same size, whose last intake was also below, near or above their three-year average, and
    where births nearby changed about as much. The range runs from the 10% point to the 90% point of their real intake, as a share of
    their average. The middle is the 50% point: half came out below it and half above. Where fewer than 50 earlier cases match, births are left out, and then the last intake.
    """

    def __init__(self, groups=GROUPS):
        self.groups = groups

    @staticmethod
    def sort(d: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({
            "size": np.digitize(d.level, SIZES), "way": np.digitize(d.r0, WAY), "born": np.digitize(d.births_wide.fillna(1), BORN),
        }, index=d.index)

    def fit(self, d: pd.DataFrame):
        ratio, k = d.actual / d.level, self.sort(d)
        self.tables = []
        for g in self.groups:
            by = ratio.groupby([k[c] for c in g])
            t = by.quantile([0.1, 0.9, 0.5]).unstack()[[0.1, 0.9, 0.5]]
            t["n"] = by.size()
            self.tables.append(t[t.n >= LEAST])
        return self

    def predict(self, d: pd.DataFrame) -> pd.DataFrame:
        """Low, high, middle, the number of earlier cases behind them, and which grouping was used (0 is the finest)."""
        k, out = self.sort(d), np.full((len(d), 5), np.nan)
        for i, (g, t) in enumerate(zip(self.groups, self.tables)):
            want = pd.MultiIndex.from_frame(k[list(g)]) if len(g) > 1 else pd.Index(k[g[0]])
            v = t.reindex(want).to_numpy()
            m = np.isnan(out[:, 0]) & np.isfinite(v[:, 0])
            out[m, :4], out[m, 4] = v[m], i
        out[:, :3] *= d.level.to_numpy()[:, None]
        return pd.DataFrame(out, columns=["low", "high", "middle", "cases", "grouping"], index=d.index)


def known(past: Past, o: int, h: int, first: int = 2014, recent: int | None = None) -> pd.DataFrame:
    """Earlier forecasts whose outcome was known when a forecast was made from January ``o``: start ``k`` with ``k + h`` no later than ``o``."""
    starts = [k for k in range(first, o - h + 1) if recent is None or k + h > o - recent]
    d = pd.concat([past.rows(k, h).assign(start=k) for k in starts], ignore_index=True)
    return d[d.actual > 0].reset_index(drop=True)


class Trees:
    """Boosted trees for the intake as a multiple of the school's recent level, fitted to the smallest typical error in children."""

    def __init__(self, features=FEATURES, **settings):
        self.features = list(features)
        self.settings = {"max_iter": 200, "learning_rate": 0.05, "max_leaf_nodes": 15, "min_samples_leaf": 200, "l2_regularization": 1.0, **settings}

    def fit(self, d: pd.DataFrame):
        from sklearn.ensemble import HistGradientBoostingRegressor

        self.m = HistGradientBoostingRegressor(loss="absolute_error", early_stopping=False, random_state=0, **self.settings)
        self.m.fit(d[self.features], d.actual / d.level - 1, sample_weight=d.level)
        return self

    def predict(self, d):
        return np.maximum(d.level.to_numpy() * (1 + self.m.predict(d[self.features])), 0)


class Line:
    """A plain weighted sum of the last three intakes, the last three moved by births, and little else. Fitted to the typical error too."""

    columns = ("now", "level", "back2", "born_now", "born_level", "born_wide", "around")

    def x(self, d):
        births = d.births_near - 1
        return np.column_stack([
            d.now, d.level, d.back2, d.level * births, d.now * births, d.level * (d.births_wide - 1), d.level * (d.around_change.fillna(1) - 1),
            d.level * (d.council_births - 1), d.level * (d.council_change - 1),
        ]) / d.level.to_numpy()[:, None]

    def fit(self, d):
        # least absolute error by reweighted least squares
        x, y, w = self.x(d), (d.actual / d.level).to_numpy(), d.level.to_numpy()
        self.b = np.linalg.lstsq(x, y, rcond=None)[0]
        for _ in range(40):
            v = np.sqrt(w / np.maximum(np.abs(y - x @ self.b), 0.01))
            b = np.linalg.lstsq(x * v[:, None], y * v, rcond=None)[0]
            if np.abs(b - self.b).max() < 1e-5:
                break
            self.b = b
        return self

    def predict(self, d):
        return np.maximum(d.level.to_numpy() * (self.x(d) @ self.b), 0)
