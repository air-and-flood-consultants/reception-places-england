"""Read the raw downloads into tidy tables, once. The results are kept in <raw>/work so later steps are quick.

    python scripts/read_raw.py births --raw <folder>
    python scripts/read_raw.py schools --raw <folder>
    python scripts/read_raw.py places --raw <folder>
"""

from __future__ import annotations

import argparse
import io
import re
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
import requests

YEARS = range(2012, 2027)
FIRST_BIRTHS = 2007
SHEET = {"2018.zip": "Births - Total", "2019.xlsx": "Births - Total", "2020.zip": "Births - Total"}
USE = {"2018.zip": range(2007, 2019), "2019.xlsx": [2019], "2020.zip": [2020], "2021.xlsx": [2021], "2022.xlsx": [2022], "2023.xlsx": [2023], "2024.xlsx": [2024]}
GEO = "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"


def read_births(path: Path) -> pd.DataFrame:
    """Every year in one edition: mid-year, small area, births to mothers of all ages. Slow the first time, then kept."""
    kept = path.parents[1] / "work" / f"births_{path.stem}.csv.gz"
    if kept.exists():
        return pd.read_csv(kept)
    f = path
    if path.suffix == ".zip":
        z = zipfile.ZipFile(path)
        f = io.BytesIO(z.read(next(i for i in z.infolist() if i.filename.lower().endswith(".xlsx"))))
    sheet = openpyxl.load_workbook(f, read_only=True)[SHEET.get(path.name, "1")]
    rows, head, year = [], None, 0
    for r in sheet.iter_rows(values_only=True):
        if isinstance(r[0], str) and r[0].strip() == "Mid-year":
            head = r
            continue
        if head and r[0]:  # some editions write the year only on its first row
            m = re.search(r"\b(20\d\d)\b", str(r[0]))
            year = int(m[1]) if m else 0
        if year >= FIRST_BIRTHS and re.fullmatch(r"E01\d{6}", str(r[3]).strip()):
            rows.append((year, str(r[3]).strip(), sum(int(v) for v in r[5:8])))  # three age groups of the mother
    print(path.name, [str(c)[:44] for c in head[3:]], len(rows), "rows", flush=True)
    d = pd.DataFrame(rows, columns=["year", "lsoa", "births"])
    d.to_csv(kept, index=False)
    return d


def arcgis(name: str, fields: str) -> pd.DataFrame:
    out, at = [], 0
    while True:
        q = {"where": "1=1", "outFields": fields, "returnGeometry": "false", "f": "json", "resultOffset": at, "resultRecordCount": 1000, "orderByFields": fields.split(",")[0]}
        r = requests.get(f"{GEO}{name}/FeatureServer/0/query", params=q, timeout=120).json()
        if "features" not in r:
            raise RuntimeError(r)
        out += [f["attributes"] for f in r["features"]]
        if not r["features"] or not r.get("exceededTransferLimit"):
            return pd.DataFrame(out)
        at += len(r["features"])


def births(raw: Path):
    work = raw / "work"
    work.mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        d = dict(zip(USE, ex.map(read_births, [raw / "births" / k for k in USE])))
    first = pd.concat([v[v.year.isin(USE[k])] for k, v in d.items()])
    first.to_csv(work / "births.csv.gz", index=False)
    last = d["2021.xlsx"].groupby("year").births.sum()
    a = first.groupby("year").births.sum()
    print("England, births as first published, and the change in the edition of December 2022:")
    for y in a.index:
        print(y, a[y], f"{last[y] / a[y] - 1:+.3%}" if y in last.index else "")
    m = first[first.year <= 2020].merge(d["2021.xlsx"], on=["year", "lsoa"], how="outer", suffixes=("", "_later")).query("year <= 2020")
    print("small areas and years whose figure changed later:", f"{(m.births.fillna(0) != m.births_later.fillna(0)).mean():.2%}")


def read_schools(args) -> pd.DataFrame:
    raw, y = args
    if y < 2019:
        z = zipfile.ZipFile(raw / "spc" / f"{y}.zip")
        name = next(i.filename for i in z.infolist() if re.search(r"(school_level|schools)_ncyear", i.filename, re.I))
        f = z.open(name)
    elif y == 2019:
        z = zipfile.ZipFile(raw / "spc" / "2019.zip")
        f = z.open(next(i.filename for i in z.infolist() if i.filename.endswith("pupil_characteristics_UD.csv")))
    else:
        f = open(raw / "spc" / f"{y}.csv", "rb")
    d = pd.read_csv(f, dtype=str, encoding="latin-1", low_memory=False)
    d.columns = [re.sub(r"[^a-z0-9]+", "_", c.lower().replace("ï»¿", "")).strip("_") for c in d.columns]
    if "geographic_level" in d.columns:  # the 2019 file also holds council, region and England totals
        d = d[d.geographic_level == "School"]
    pick = lambda *names: next(d[n] for n in names if n in d.columns)  # noqa: E731
    out = pd.DataFrame({
        "year": y, "urn": pick("urn"), "la_code": pick("new_la_code"), "old_la": pick("old_la_code"), "la": pick("la_name"), "estab": pick("estab"),
        "name": pick("school_name"), "phase": pick("phase_type_grouping", "phase_of_education", "form_7_school_type_description", "school_type"),
        "kind": pick("typeofestablishment_name", "type_of_establishment", "typeofestablishment", "phase_type_grouping"),
    })
    odd = 0
    for label, end in (("nursery", "nursery_2"), ("reception", "reception"), ("year1", "year_group_1"), ("year2", "year_group_2")):
        cols = [c for c in d.columns if re.fullmatch(rf"(part|full)_time_(girls|boys|female|male)_{end}", c)]
        assert len(cols) == 4, (y, end, cols)
        # until 2014 a count of 1 or 2 is hidden as "x"; 1.5 is at most half a child out for each of the four columns
        v = d[cols].apply(lambda s: pd.to_numeric(s.str.replace(",", "").replace("x", "1.5"), errors="coerce"))
        if label == "reception":
            odd = int(v.isna().any(axis=1).sum())
        out[label] = v.sum(axis=1, min_count=4)
    print(y, len(out), "rows;", odd, "without a reception figure;", int(out.reception.sum()), "in reception;", dict(out[out.reception > 0].phase.value_counts()), flush=True)
    return out


def schools(raw: Path):
    work = raw / "work"
    work.mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        d = pd.concat(ex.map(read_schools, [(raw, y) for y in YEARS]))
    d = d[pd.to_numeric(d.urn, errors="coerce").notna()]
    d.to_csv(work / "rolls.csv.gz", index=False)


def places(raw: Path):
    work = raw / "work"
    work.mkdir(exist_ok=True)
    g =pd.read_csv(raw / "gias/register.csv", dtype=str, encoding="cp1252", low_memory=False)
    keep = ["URN", "LA (code)", "LA (name)", "EstablishmentNumber", "EstablishmentName", "TypeOfEstablishment (name)", "EstablishmentTypeGroup (name)",
            "EstablishmentStatus (name)", "PhaseOfEducation (name)", "OpenDate", "CloseDate", "StatutoryLowAge", "StatutoryHighAge", "SchoolCapacity", "Postcode",
            "Easting", "Northing", "GOR (name)", "UrbanRural (name)", "ReligiousCharacter (name)"]
    g[keep].to_csv(work / "register.csv.gz", index=False)
    print("register", len(g), "links", pd.read_csv(raw / "gias/links.csv", encoding="cp1252", dtype=str).columns.tolist())
    c = arcgis("LSOA_2021_EW_BSC_V4_RUC", "LSOA21CD,BNG_E,BNG_N")
    lu = arcgis("LSOA11_LSOA21_LAD22_EW_LU_v5", "LSOA11CD,LSOA21CD")
    lu[lu.LSOA11CD.str.startswith("E")].to_csv(work / "lsoa_lookup.csv", index=False)
    old = lu.merge(c, on="LSOA21CD").groupby("LSOA11CD")[["BNG_E", "BNG_N"]].mean().reset_index()
    new = c.rename(columns={"LSOA21CD": "LSOA11CD"})
    both = pd.concat([old.assign(edition=2011), new.assign(edition=2021)]).rename(columns={"LSOA11CD": "lsoa", "BNG_E": "e", "BNG_N": "n"})
    both = both[both.lsoa.str.startswith("E")]
    both.to_csv(work / "lsoa.csv", index=False)
    print("small areas", both.groupby("edition").size().to_dict(), np.round(both[["e", "n"]].describe().loc[["min", "max"]].to_numpy()).tolist())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("what", choices=["births", "schools", "places"])
    ap.add_argument("--raw", required=True, type=Path)
    a = ap.parse_args()
    {"births": births, "schools": schools, "places": places}[a.what](a.raw)
