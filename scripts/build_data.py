"""Make the tables in data/ from the tidy tables that read_raw.py wrote.

    python scripts/build_data.py --raw <folder>

data/schools.csv.gz   one row for each school: number, name, council, position, and children in reception each January from 2012 to 2026.
                      0 means that the count lists the school with no child in reception. Blank means that it has no figure
data/births.csv.gz    births near each school in each year to 30 June, from 2007 to 2024
data/england.npz      England on a 250 m grid, so that places outside it are refused
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2012, 2027))
BIRTH_YEARS = list(range(2007, 2025))
MAINSTREAM = {"Primary", "Secondary", "Middle Deemed Primary", "Middle Deemed Secondary", "State-funded primary", "State-funded secondary"}
REACH = {"near": 100, "wide": 400}  # births a year inside the distance that sets how quickly small areas stop counting
REACH_YEARS = list(range(2007, 2013))  # the births that set that distance: all known before the earliest forecast that anything is fitted on


class Groups:
    """Join school numbers that are one school, never two that were open in the same January."""

    def __init__(self, years: dict):
        self.up = {k: k for k in years}
        self.years = {k: set(v) for k, v in years.items()}

    def find(self, a):
        while self.up[a] != a:
            self.up[a] = self.up[self.up[a]]
            a = self.up[a]
        return a

    def join(self, a, b) -> bool:
        a, b = self.find(a), self.find(b)
        if a == b or self.years[a] & self.years[b]:
            return False
        self.up[a] = b
        self.years[b] |= self.years.pop(a)
        return True


def link(rolls: pd.DataFrame, links: pd.DataFrame) -> pd.Series:
    g = Groups(rolls.groupby("urn").year.apply(set).to_dict())
    n = {"same council and school number": 0, "register says successor": 0, "only one partner had a reception": 0}
    for _, u in rolls.sort_values("year").groupby("laestab").urn:
        u = list(dict.fromkeys(u))
        n["same council and school number"] += sum(g.join(a, b) for a, b in zip(u, u[1:]))
    known = set(g.up)
    s = links[links.LinkType.isin(["Successor", "Successor - merged", "Successor - amalgamated"]) & links.URN.isin(known) & links.LinkURN.isin(known)]
    came_from = s.groupby("LinkURN").URN.nunique()
    went_to = s.groupby("URN").LinkURN.nunique()
    for a, b in zip(s.URN, s.LinkURN):
        if came_from[b] == 1 and went_to[a] == 1 and g.join(a, b):
            n["register says successor" if s[(s.URN == a)].LinkType.iloc[0] == "Successor" else "only one partner had a reception"] += 1
    print("numbers joined:", n)
    return pd.Series({u: g.find(u) for u in g.up})


def england(raw: Path) -> np.ndarray:
    """A 250 m grid of England, row 0 in the south. The outline is fetched from the Office for National Statistics the first time."""
    import geopandas
    import rasterio.features
    import requests
    from rasterio.transform import from_origin

    path = raw / "ons/countries.geojson"
    if not path.exists():
        url = "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Countries_December_2025_Boundaries_UK_BGC/FeatureServer/0/query"
        r = requests.get(url, params={"where": "CTRY25CD='E92000001'", "outSR": 27700, "outFields": "CTRY25NM", "f": "geojson"}, timeout=120)
        r.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text)
    shape = geopandas.read_file(path).geometry.iloc[0]
    return rasterio.features.rasterize([(shape, 1)], (2800, 2800), transform=from_origin(0, 700_000, 250, 250), all_touched=True, dtype="uint8")[::-1].astype(bool)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", required=True, type=Path)
    raw = ap.parse_args().raw
    work = raw / "work"
    r = pd.read_csv(work / "rolls.csv.gz", dtype={"old_la": str, "estab": str, "la_code": str, "name": str, "phase": str, "kind": str, "la": str}, low_memory=False)
    listed = r[r.phase.isin(MAINSTREAM)]
    r = listed[listed.reception > 0].sort_values(["year", "reception"]).drop_duplicates(["urn", "year"], keep="last")
    r["laestab"] = r.old_la.str.strip() + "/" + r.estab.str.strip().str.replace(r"\.0$", "", regex=True)
    r["school"] = r.urn.map(link(r, pd.read_csv(raw / "gias/links.csv", encoding="cp1252")))
    assert not r.duplicated(["school", "year"]).any()
    wide = r.pivot(index="school", columns="year", values="reception").reindex(columns=YEARS)
    # a January in which the count lists the school, under any of its numbers, with no child in reception: 0, not blank
    none = listed[listed.reception == 0].assign(school=lambda d: d.urn.map(r.drop_duplicates("urn").set_index("urn").school)).dropna(subset="school")
    none = none.assign(z=0.0).pivot_table(index="school", columns="year", values="z").reindex(index=wide.index, columns=YEARS)
    print("Januaries with a 0:", (none.notna() & wide.isna()).sum().to_dict())
    wide = wide.fillna(none)
    nursery = r.pivot(index="school", columns="year", values="nursery").reindex(columns=YEARS)
    last = r.sort_values("year").groupby("school").tail(1).set_index("school")
    reg = pd.read_csv(work / "register.csv.gz", low_memory=False).set_index("URN")
    d = last[["urn", "year"]].rename(columns={"year": "last_year"}).join(reg, on="urn")
    s = pd.DataFrame({
        "urn": d.urn, "name": d["EstablishmentName"], "council": d["LA (name)"], "region": d["GOR (name)"], "postcode": d["Postcode"], "e": d["Easting"], "n": d["Northing"],
        "kind": d["EstablishmentTypeGroup (name)"], "faith": ~d["ReligiousCharacter (name)"].fillna("None").isin(["None", "Does not apply"]),
        "status": d["EstablishmentStatus (name)"], "closed": d["CloseDate"], "last_year": d.last_year,
    })
    assert s[["name", "council", "e", "n"]].notna().all().all()
    # a school that changed number since January 2026: give the number that people will look up now
    now = pd.read_csv(raw / "gias/links.csv", encoding="cp1252")
    now = now[(now.LinkType == "Successor") & now.LinkURN.isin(reg.index)].drop_duplicates("URN", keep="last").set_index("URN").LinkURN
    gone = s.index[(s.last_year == 2026) & (s.status == "Closed") & s.urn.isin(now.index)]
    renamed = 0
    for k in gone:
        new = now[s.urn[k]]
        if str(reg["EstablishmentStatus (name)"][new]).startswith("Open"):
            s.loc[k, ["urn", "name", "status", "closed"]] = [new, reg["EstablishmentName"][new], reg["EstablishmentStatus (name)"][new], np.nan]
            renamed += 1
    print(f"{renamed} schools have a new number since January 2026")
    s["urn"] = s.urn.astype(int)
    numbers = r.groupby("school").urn.unique()
    s.insert(1, "before", [" ".join(str(k) for k in sorted(numbers[i]) if k != u) for i, u in s.urn.items()])
    s = pd.concat([s, wide.add_prefix("r"), nursery.add_prefix("k")], axis=1).sort_values("urn")
    assert s.urn.is_unique
    for c in ("e", "n"):
        s[c] = s[c].astype(int)
    s[[c for c in s if c[0] in "rk" and c[1:].isdigit()]] = s[[c for c in s if c[0] in "rk" and c[1:].isdigit()]].round(1)
    s.to_csv(ROOT / "data/schools.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(len(s), "schools;", int((s.last_year == 2026).sum()), "with a reception in January 2026;", s[s.last_year == 2026].status.value_counts().to_dict())
    print("children by year:", {y: int(s[f"r{y}"].sum()) for y in YEARS})

    # births on one set of small areas (2011). The 2024 file uses the areas of 2021
    b = pd.read_csv(work / "births.csv.gz")
    lu = pd.read_csv(work / "lsoa_lookup.csv").drop_duplicates()
    share = 1 / lu.groupby("LSOA21CD").LSOA11CD.transform("nunique")
    new = b[b.year == 2024].merge(lu.assign(share=share), left_on="lsoa", right_on="LSOA21CD", how="left")
    assert new.LSOA11CD.notna().all()
    new = new.assign(births=new.births * new.share, lsoa=new.LSOA11CD).groupby(["year", "lsoa"], as_index=False).births.sum()
    b = pd.concat([b[b.year < 2024], new])
    (ROOT / "results").mkdir(exist_ok=True)
    b.groupby("year").births.sum().round().astype(int).to_csv(ROOT / "results/births_england.csv")
    c = pd.read_csv(work / "lsoa.csv").query("edition == 2011").set_index("lsoa")
    grid = b.pivot_table(index="lsoa", columns="year", values="births", aggfunc="sum").reindex(columns=BIRTH_YEARS)
    print("small areas with births:", len(grid), "of", len(c), "; without a position:", int((~grid.index.isin(c.index)).sum()))
    grid = grid[grid.index.isin(c.index)].fillna(0)
    at = c.loc[grid.index, ["e", "n"]].to_numpy()
    dist, near = cKDTree(at).query(s[["e", "n"]].to_numpy(), k=600)
    v = grid.to_numpy()
    usual = grid[REACH_YEARS].mean(axis=1).to_numpy()
    out = {"urn": s.urn.to_numpy()}
    for label, want in REACH.items():
        total = np.cumsum(usual[near], axis=1)
        first = np.minimum((total < want).sum(axis=1), dist.shape[1] - 1)
        scale = np.maximum(dist[np.arange(len(s)), first], 300.0)
        w = np.exp(-0.5 * (dist / scale[:, None]) ** 2)
        assert (w[:, -1] < 0.2).mean() > 0.99, (w[:, -1] < 0.2).mean()  # the 600 nearest areas are enough
        sums = np.vstack([np.einsum("ij,ijk->ik", w[i : i + 1000], v[near[i : i + 1000]]) for i in range(0, len(s), 1000)])
        out[f"{label}_m"] = scale.round().astype(int)
        for j, y in enumerate(BIRTH_YEARS):
            out[f"{label}{y}"] = sums[:, j].round(1)
        print(label, "distance scale in metres, 10th, 50th and 90th schools:", np.percentile(scale, [10, 50, 90]).round())
    pd.DataFrame(out).to_csv(ROOT / "data/births.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    grid = england(raw)
    np.savez_compressed(ROOT / "data/england.npz", england=grid)
    out_of = ~grid[s.n.to_numpy() // 250, s.e.to_numpy() // 250]
    print("schools placed outside England:", s[out_of][["urn", "name", "council", "e", "n"]].to_string() if out_of.any() else "none")
    for f in ("schools", "births"):
        print(f, f"{(ROOT / f'data/{f}.csv.gz').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
