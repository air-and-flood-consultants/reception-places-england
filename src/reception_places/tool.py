"""The three questions this tool answers, as plain functions that return plain dictionaries.

``school``   how many children are likely to be in reception at this school in each of the next three years, and how good were past forecasts?
``council``  the same for every school in a council area, in alphabetical order
``near``     the same for the schools around a spot
"""

from __future__ import annotations

import math
import re
from functools import lru_cache
from typing import NamedTuple

import numpy as np
import pandas as pd

from . import tables
from .names import ONLY_COUNCIL, _apply, level, level_council, level_query

LAST = 2026
AHEAD = (2027, 2028, 2029)
CHECKED = (2023, 2024, 2025, 2026)
YEARS = range(2012, LAST + 1)
REGISTER = "22 December 2026"
NOTE = (
    "The range is what became of 8 in 10 earlier schools like this one, so about 1 in 5 falls outside it. The middle is where half of those schools came out below and half above. It is a forecast of how many children "
    "will come if things go on as before. It does not know about new homes, a change to the number of places, a school nearby that opens or closes, "
    "or anything decided since January 2026. It is not the number of places a council must provide, and on its own it is no reason to change a school."
)
COVERS = "state primary and all-through schools in England that had a reception class in a January from 2012 to 2026. Independent, special and nursery schools are not covered"
MATCHED = (
    "size, whether the last intake was below, near or above the average, and the change in births nearby",
    "size, and whether the last intake was below, near or above the average",
    "size",
)


class NotFound(ValueError):
    """No school or place matches."""


def _whole(v):
    v = float(v)
    return int(v) if v == int(v) else round(v, 1)


def _why_not(r) -> str | None:
    """The reason there is no forecast, or None."""
    register = f"the schools register of {REGISTER} lists it as '{str(r.status).lower()}'"
    if np.isnan(r[f"r{LAST}"]):
        return f"it has no figure for reception in January {LAST}, the latest count of mainstream state schools" + ("" if str(r.status) == "Open" else f", and {register}")
    if str(r.status) != "Open":
        return f"{register}. Ask the council"
    none = [str(y) for y in range(LAST - 2, LAST + 1) if r[f"r{y}"] == 0]
    if none:
        return (f"the count shows no child in its reception in January {' and '.join(none) if len(none) < 3 else f'{none[0]}, {none[1]} and {none[2]}'}, and a forecast needs three intakes in a row. "
                "A 0 can mean a class that nobody joined, no reception class that year, or a mistake in the return. The count does not say which")
    if not np.isfinite(r.average):
        return "it has had a reception class for fewer than three Januaries, which is too short to go on"
    return None


def _listed(d: pd.DataFrame) -> pd.DataFrame:
    """Schools in the latest count with a child in reception then or in the two Januaries before. Not those that gave up their reception long ago."""
    return d[d[f"r{LAST}"].notna() & (d[[f"r{y}" for y in range(LAST - 2, LAST + 1)]] > 0).any(axis=1)]


def _band(average: float) -> dict:
    """How past forecasts did for schools of about this size."""
    return next(b for b in tables.how_good()["by_finer_size_3_years"] if b["to_below"] is None or average < b["to_below"])


def _row(r) -> dict:
    out = {
        "urn": int(r.urn), "school": r["name"], "council": r.council, "postcode": r.postcode if isinstance(r.postcode, str) else None,
        "reception_in_january": {y: _whole(r[f"r{y}"]) for y in YEARS if np.isfinite(r[f"r{y}"])},
    }
    why = _why_not(r)
    if why:
        return {**out, "forecast": None, "why_no_forecast": f"No forecast: {why}."}
    return {
        **out,
        "forecast": {y: {"likely_range": [int(r[f"low{y}"]), int(r[f"high{y}"])], "middle": int(r[f"mid{y}"]), "started": f"September {y - 1}"} for y in AHEAD},
        "average_of_last_three": round(float(r.average), 1),
    }


def _full(r) -> dict:
    out = _row(r)
    if out["forecast"]:
        for y in AHEAD:
            out["forecast"][y].update({
                "earlier_schools_behind_it": int(r[f"cases{y}"]), "matched_on": MATCHED[int(r[f"grouping{y}"])],
                "births_nearby_against_last_three_intakes": round(float(r[f"births{y}"]) - 1, 2),
            })
        b = _band(r.average)
        out["how_good_three_years_ahead"] = {
            "schools_with_an_average_intake_of": f"{b['from']} or more" if b["to_below"] is None else f"{b['from']} to {b['to_below'] - 1}",
            "the_middle_was_out_by": b["typical_error"], "and_read_too_high_by": b["too_high_by"], "real_intakes_inside_the_range": b["inside"],
        }
        g = tables.how_good()["by_region_3_years"][r.region]
        out["how_good_in_this_region"] = {
            "region": r.region, "the_middle_was_out_by": g["typical_error"], "and_read_too_high_by": g["too_high_by"], "last_intake_again_was_out_by": g["last"],
            "real_intakes_inside_the_range": g["inside"],
        }
    checked = [y for y in CHECKED if np.isfinite(r[f"was{y}"]) and np.isfinite(r[f"r{y}"])]
    out["past_forecasts_three_years_ahead"] = [
        {"january": y, "made_from": y - 3, "range_then": [int(r[f"waslow{y}"]), int(r[f"washigh{y}"])], "middle_then": round(float(r[f"wasmid{y}"])), "came": _whole(r[f"r{y}"]),
         "inside": bool(r[f"waslow{y}"] <= r[f"r{y}"] <= r[f"washigh{y}"])}
        for y in checked
    ]
    return {**out, "note": NOTE}


def _tidy(q) -> str:
    return " ".join(str(q).split())


class Names(NamedTuple):
    """How one school can be found. ``row`` is its row in the table, the rest is levelled."""

    row: int
    name: str
    full: str  # the name and the council
    council: str
    postcode: str


@lru_cache(maxsize=1)
def _levelled() -> list[Names]:
    """Every school, in the order of the alphabet."""
    s = tables.schools().sort_values(["name", "council", "urn"])
    towns = {c: level_council(c) for c in s.council.unique()}
    codes = s.postcode.fillna("").str.replace(" ", "").str.lower()
    return [Names(i, level(a), level(f"{a} {c}"), towns[c], p) for i, a, c, p in zip(s.index, s.name, s.council, codes)]


def _holds(name: str, words: list[str]) -> bool:
    """Whether every one of the words is somewhere in the name, in any order."""
    return all(w in name for w in words)


def _find(among: list[Names], typed: str, in_one_council: bool = False) -> tuple[list[int], int]:
    """The rows of the schools that typed words can mean, best first, and how many more have all the words in their names when the first ones have exactly that name.

    ``among`` is all or some of ``_levelled()``. The page's search box goes by the same rule: every word must be in the school's name or its council's. So
    "St Joseph's Primary School" finds St Joseph's Catholic Primary School. The page lists the exact names first and the others after them.
    """
    want, words, town = level(typed), level_query(typed), level_council(typed)
    each = words.split()
    exact = [r for r in among if want in (r.name, r.full)]
    if exact:
        # when the council was typed too, the others are those of that council
        with_council = any(r.name != want for r in exact)
        return _best_first(exact, want), sum(_holds(r.full if with_council else r.name, each) for r in among if want not in (r.name, r.full))
    if in_one_council and each:  # "York Road" in York: the council's own name must not stand in for a word
        hit = [r for r in among if _holds(r.name, each)]
        if hit:
            return _best_first(hit, words), 0
    for w in (words, _apply(words, ONLY_COUNCIL)):  # then "City of York" as "York"
        each = w.split()
        hit = [r for r in among if each and (_holds(r.full, each) or r.council == town)]
        if hit:
            return _best_first(hit, w), 0
    return [], 0


def _best_first(rows: list[Names], words: str) -> list[int]:
    """Names that start with the words, then schools of the council of that name, then names that hold the words, then the rest. Each group stays in the order of the alphabet."""
    town, each = _apply(words, ONLY_COUNCIL), words.split()
    return [r.row for r in sorted(rows, key=lambda r: 1 if r.name.startswith(words) else 2 if r.council == town else 3 if _holds(r.name, each) else 4)]


@lru_cache(maxsize=1)
def _councils() -> dict[str, str]:
    """Every council in the table by its levelled name."""
    return {level_council(c): c for c in sorted(tables.schools().council.unique())}


def _council(name: str) -> str:
    if not _tidy(name):
        raise NotFound("Give the name of a council.")
    names = _councils()
    want = level_council(name)
    if want in names:
        return names[want]
    if want == "london":
        raise NotFound("London is 33 councils. Give the borough, such as Camden, or 'City of London'.")
    # areas that ended in a reorganisation ("Pre-LGR 2019 Dorset") can be asked for by that full name, but are not suggested
    near = [c for k, c in names.items() if want and not c.startswith("Pre-LGR") and (f" {want}" in f" {k}" or f" {k} " in f" {want} ")]
    raise NotFound(f"There is no council called {_tidy(name)} in the table. It covers England only, and goes by the council that runs schools, which can be the county."
                   + (f" Did you mean {' or '.join(near[:5])}?" if near else ""))


def school(query: str, council: str | None = None) -> dict:
    """One school by its number (URN), full postcode or name, or by words of its name and council. Several matches come back as a short list to choose from."""
    s, q, more = tables.schools(), _tidy(query), 0
    area = _council(council) if council else None
    if len(level(q)) < 3:
        raise NotFound("Give a school's name, full postcode or number (URN).")
    joined = q.replace(" ", "").upper()
    if q.isdecimal():
        hit = s[(s.urn == int(q)) | s.before.fillna("").str.split().map(lambda v: q in v)]
    elif re.fullmatch(r"[A-Z]{1,2}\d[A-Z\d]?", joined):
        raise NotFound(f"{q} is a postcode district, not one place. Give a full postcode such as SE1 6HR, or a school's name.")
    elif re.fullmatch(r"[A-Z]{1,2}\d[A-Z\d]?\d[A-Z]{2}", joined):
        hit = s[s.postcode.fillna("").str.replace(" ", "").str.upper() == joined].sort_values(["name", "council", "urn"])
        if hit.empty:
            raise NotFound(f"No school in the table has the postcode {q}. This tool looks up schools' own postcodes, not homes. For the schools around a spot, "
                           f"use 'near' with its latitude and longitude. It covers {COVERS}.")
    else:
        among, words = _levelled(), q
        code = re.search(r"\b([a-z]{1,2}\d[a-z\d]?) ?(\d[a-z]{2})\b", level(q))
        if code:  # a name and a postcode
            among, words = [r for r in among if r.postcode == code[1] + code[2]], level(q).replace(code[0], " ")
        if area:
            here = level_council(area)
            among = [r for r in among if r.council == here]
        found, more = _find(among, words, bool(area))
        hit = s.loc[found]
    if area:
        hit = hit[hit.council == area]
    if hit.empty:
        fewer = "" if q.isdecimal() else " Try fewer words of the name, or the school's full postcode."
        raise NotFound(f"No school in the table matches {q}{f' in {area}' if area else ''}.{fewer} It covers {COVERS}.")
    # schools with exactly the typed name were found, and other names hold all its words too: say so, because one of those may be meant
    others = {"other_schools_with_all_these_words": more} if more else {}
    if len(hit) > 1:
        return {"matches": len(hit), **others, "choose_one": [{"urn": int(r.urn), "school": r["name"], "council": r.council, "postcode": r.postcode if isinstance(r.postcode, str) else None}
                                                    for _, r in hit.head(20).iterrows()]}
    return {**_full(hit.iloc[0]), **others}


def council(name: str) -> dict:
    """Every school in a council area with a reception in the latest counts, in alphabetical order. Not a ranking."""
    c = _council(name)
    d = tables.schools()
    d = _listed(d[d.council == c]).sort_values(["name", "urn"])
    if d.empty:
        raise NotFound(f"{c} had no school with a reception class in January {LAST}.")
    rows = [_row(r) for _, r in d.iterrows()]
    every = tables.schools().query("council == @c")
    tried = [(every[f"r{y}"] >= every[f"waslow{y}"]) & (every[f"r{y}"] <= every[f"washigh{y}"]) for y in CHECKED]
    count = sum(int(((every[f"r{y}"] > 0) & every[f"was{y}"].notna()).sum()) for y in CHECKED)
    tried = [t & (every[f"r{y}"] > 0) for t, y in zip(tried, CHECKED)]
    zeros = sum(int(((every[f"r{y}"] == 0) & every[f"was{y}"].notna()).sum()) for y in CHECKED)
    return {
        "council": c, "schools": len(rows), f"with_no_child_in_reception_in_{LAST}": int((d[f"r{LAST}"] == 0).sum()), "with_a_forecast": sum(bool(r["forecast"]) for r in rows),
        "children_in_reception": {y: _whole(every[f"r{y}"].sum()) for y in (2016, 2021, LAST)},
        "past_forecasts_here_three_years_ahead": {"tested": count, "real_intakes_inside_the_range": round(sum(int(t.sum()) for t in tried) / count, 2) if count else None,
                                                  "not_scored_because_the_count_was_0": zeros},
        "in_alphabetical_order": rows, "note": NOTE,
    }


def near(x: float, y: float, km: float = 2.0) -> dict:
    """The schools within ``km`` of a spot in a straight line, nearest first. ``x, y`` are easting and northing, or latitude and longitude."""
    if not (math.isfinite(km) and 0 < km <= 10):
        raise NotFound("The distance must be more than 0 and at most 10 km.")
    e, n = float(x), float(y)
    if 49 <= e <= 56 and -7 <= n <= 2.5:
        from pyproj import Transformer

        e, n = Transformer.from_crs(4326, 27700, always_xy=True).transform(n, e)
    if not tables.in_england(e, n):
        raise NotFound(f"{x}, {y} is not in England. Give latitude then longitude, or easting then northing in metres.")
    d = _listed(tables.schools())
    away = np.hypot(d.e - e, d.n - n)
    first = d.loc[away.idxmin()]
    d = d.assign(away=away)[away <= km * 1000].sort_values(["away", "urn"])
    if d.empty:
        raise NotFound(f"No school with a reception class within {km:g} km. The nearest is {first['name']}, {first.council}, {away.min() / 1000:.1f} km away in a straight line.")
    return {
        "easting": round(e), "northing": round(n), "within_km": float(km), "schools": len(d),
        "nearest_first": [{**_row(r), "km_away": round(r.away / 1000, 1)} for _, r in d.head(30).iterrows()],
        "note": "Distances are straight lines to the school's position in the register. Schools across the border in Wales or Scotland are not listed. " + NOTE,
    }


def sheet(name: str) -> pd.DataFrame:
    """A council's schools as a table for a spreadsheet. The caution goes in every row, because rows get copied without the page around them."""
    c = council(name)
    out = []
    for r in c["in_alphabetical_order"]:
        v = {"urn": r["urn"], "school": r["school"], "council": r["council"], "postcode": r["postcode"]}
        v.update({f"reception_january_{y}": r["reception_in_january"].get(y) for y in range(LAST - 4, LAST + 1)})
        for y in AHEAD:
            lo, hi = r["forecast"][y]["likely_range"] if r["forecast"] else (None, None)
            v[f"likely_low_january_{y}"], v[f"likely_high_january_{y}"] = lo, hi
            v[f"middle_january_{y}"] = r["forecast"][y]["middle"] if r["forecast"] else None
        v["no_forecast_because"] = r.get("why_no_forecast")
        v["caution"] = "Range that held 8 in 10 earlier schools like this one. Does not know of new homes, changed places or closures. Not a reason on its own to change a school. Do not add the columns up for a council total. Made December 2026 from the January 2026 count."
        out.append(v)
    d = pd.DataFrame(out)
    whole = [k for k in d if k.startswith(("likely_", "middle_"))]
    d[whole] = d[whole].astype("Int64")
    return d


__all__ = ["school", "council", "near", "sheet", "NotFound"]
