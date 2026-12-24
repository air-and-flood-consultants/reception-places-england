"""Test every method on the intakes of January 2023 to 2026, then write the forecasts for January 2027 to 2029.

    python scripts/evaluate.py trees      # fits the boosted trees; about ten minutes on two cores
    python scripts/evaluate.py            # everything else, under a minute; uses what the first command wrote

Every forecast uses only what was known on 31 December of the year it is made from. ``results/metrics.json`` holds every number quoted.
"""

from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")  # two programs with one thread each are faster than one with two

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from reception_places.model import FIRST, HORIZONS, LAST, RECENT, SIMPLE, SIZES, Line, Past, Ranges, Trees, known, simple  # noqa: E402

TEST = range(2023, 2027)
CHOICE = range(2020, 2023)
PUBLISHED = "middle"
TRIED_FIRST = ("last", "trend", "last_births", "mean3", "mean3_births")  # the simple methods scored before the test was seen; the others came after
MARGIN = 0.10
FINE = (4, 6, 8, 12, 14, 20, 24, 28, 31, 35, 40, 47, 55, 61, 70, 90)  # only to report where the range does well and badly
OTHER = {
    "fewer leaves": dict(max_leaf_nodes=7), "more leaves": dict(max_leaf_nodes=31), "half the rounds": dict(max_iter=100),
}


def load() -> Past:
    return Past(*(pd.read_csv(ROOT / f"data/{k}.csv.gz", low_memory=False) for k in ("schools", "births")))


def scored(past, year, h):
    d = past.rows(year - h, h)
    return d[d.actual > 0].reset_index(drop=True)


def fit_one(job):
    """One fit of the trees. ``fold`` leaves a fifth of the councils out of the fit and predicts only them."""
    year, h, what, settings, first, fold = job
    past = load()
    test, train = scored(past, year, h), known(past, year - h, h, first=first)
    if fold is not None:
        test, train = test[test.council % 5 == fold], train[train.council % 5 != fold]
    v = Trees(**settings).fit(train).predict(test)
    return pd.DataFrame({"what": what, "year": year, "h": h, "i": test.i, "value": v.round(2)}), job[:3], len(train)


def trees():
    jobs = [(y, h, "trees", {}, 2014, None) for h in HORIZONS for y in [*CHOICE, *TEST] if y - h - h >= 2014]
    jobs += [(y, 3, "councils left out", {}, 2014, f) for y in TEST for f in range(5)]
    jobs += [(y, 3, k, v, 2014, None) for k, v in OTHER.items() for y in TEST]
    jobs += [(y, 3, "first year 2015", {}, 2015, None) for y in TEST]
    t0, out = time.time(), []
    with ProcessPoolExecutor(2) as ex:
        for d, name, n in ex.map(fit_one, jobs):
            out.append(d)
            print(f"{len(out)}/{len(jobs)} {name} {n} rows {time.time() - t0:.0f} s", flush=True)
    pd.concat(out).to_csv(ROOT / "results/trees.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})


def miss(v, y):
    e = np.asarray(v) - np.asarray(y)
    return {"typical_error": round(float(np.abs(e).mean()), 3), "too_high_by": round(float(e.mean()), 3),"within_5": round(float((np.abs(e) <= 5).mean()), 3)}


def gain_range(e_new, e_old, council, draws=4000):
    """How much smaller the error is, as a share, and its 95% range when the councils are drawn again."""
    a, b = (np.bincount(council, e, council.max() + 1) for e in (e_new, e_old))
    pick = np.random.default_rng(0).integers(0, len(a), (draws, len(a)))
    g = 1 - a[pick].sum(axis=1) / b[pick].sum(axis=1)
    return {"gain": round(float(1 - a.sum() / b.sum()), 3), "range_95pct": [round(float(v), 3) for v in np.percentile(g, [2.5, 97.5])]}


def inside(r, y):
    lo, hi = r.low.round(), r.high.round()
    e = np.column_stack([y - r.low, y - r.high])
    loss = np.where(e > 0, e * [0.1, 0.9], -e * [0.9, 0.1]).mean()
    return {"inside": round(float(((y >= lo) & (y <= hi)).mean()), 3), "below": round(float((y < lo).mean()), 3), "above": round(float((y > hi).mean()), 3),
            "typical_width": round(float((hi - lo).mean()), 1), "range_score": round(float(loss), 3)}


def main():
    past = load()
    past.rows = lru_cache(maxsize=None)(past.rows)  # the same rows are asked for many times
    s = past.schools
    kept = pd.read_csv(ROOT / "results/trees.csv.gz")
    m = {"published": PUBLISHED, "margin_set_before_the_test": MARGIN}
    frames, whole_test = {}, {}
    for h in HORIZONS:
        for y in [*CHOICE, *TEST]:
            d = scored(past, y, h)
            p = simple(d, h)
            if y - h - h >= 2014:
                p["line"] = Line().fit(known(past, y - h, h)).predict(d)
                t = kept[(kept.what == "trees") & (kept.year == y) & (kept.h == h)].set_index("i").value
                p["trees"] = t.reindex(d.i).to_numpy()
                assert np.isfinite(p["trees"]).all(), (y, h)
            ranges = Ranges().fit(known(past, y - h, h, recent=RECENT))
            r = ranges.predict(d)
            p["middle"] = r.middle.to_numpy()
            if h == 3 and y in TEST:  # also the schools that are not scored
                a = past.rows(y - h, h)
                whole_test[y] = pd.concat([a, ranges.predict(a)], axis=1).assign(none=past.none[a.i, y - FIRST])
            frames[y, h] = pd.concat([d.assign(year=y), pd.DataFrame(p).add_prefix("m_"), r], axis=1)
    names = [*SIMPLE, "line", "trees"]
    for label, years in (("choice_2020_to_2022", CHOICE), ("test_2023_to_2026", TEST)):
        m[label] = {}
        for h in HORIZONS:
            f = pd.concat([frames[y, h] for y in years])
            m[label][f"years_ahead_{h}"] = {"forecasts": len(f), **{k: miss(f[f"m_{k}"], f.actual) for k in names if f[f"m_{k}"].notna().all()}}
    f = pd.concat([frames[y, 3] for y in TEST], ignore_index=True)
    err = {k: np.abs(f[f"m_{k}"] - f.actual).to_numpy() for k in names}
    best = min(SIMPLE, key=lambda k: err[k].mean())
    m["best_simple_in_the_test"] = best
    m["best_simple_2020_to_2022"] = min(SIMPLE, key=lambda k: m["choice_2020_to_2022"]["years_ahead_3"][k]["typical_error"])
    m["best_simple_in_the_test_of_those_tried_first"] = min(TRIED_FIRST, key=lambda k: err[k].mean())
    m["gain_over_best_simple_3_years"] = {k: gain_range(err[k], err[best], f.council.to_numpy()) for k in ("line", "trees")}
    m["gain_over_average_3_years"] = {k: gain_range(err[k], err["mean3"], f.council.to_numpy()) for k in ("half_half", "mean3_half_births", "middle", "line", "trees")}
    # a formula in one line, named by the second independent check: the same readings without the idea of schools like this one
    line = {k: pd.concat([frames[y, 3] for y in years], ignore_index=True) for k, years in (("choice", CHOICE), ("test", TEST))}
    line = {k: (v, np.abs((v.now + v.level) / 2 * (1 + v.births_wide) / 2 - v.actual).to_numpy()) for k, v in line.items()}
    london = s.region.to_numpy()[f.i] == "London"
    m["one_line_formula_3_years"] = {
        "choice_2020_to_2022": round(float(line["choice"][1].mean()), 3), "test_2023_to_2026": round(float(line["test"][1].mean()), 3),
        "london_in_the_test": round(float(line["test"][1][london].mean()), 3), "gain_of_the_middle_over_it": gain_range(err[PUBLISHED], line["test"][1], f.council.to_numpy()),
    }
    m["middles_added_up_against_real_3_years"] = round(float(f.m_middle.sum() / f.actual.sum() - 1), 3)
    m["gain_of_trees_over_line_3_years"] = gain_range(err["trees"], err["line"], f.council.to_numpy())
    m["gain_of_published_over_last_3_years"] = gain_range(err[PUBLISHED], err["last"], f.council.to_numpy())
    m["trees_pass_the_margin"] = bool(m["gain_over_best_simple_3_years"]["trees"]["gain"] >= MARGIN)
    f1 = pd.concat([frames[y, 1] for y in TEST])
    m["gain_of_trees_1_year"] = gain_range(np.abs(f1.m_trees - f1.actual).to_numpy(), np.abs(f1[f"m_{PUBLISHED}"] - f1.actual).to_numpy(), f1.council.to_numpy())
    m["by_year_3_years"] = {str(y): {k: miss(frames[y, 3][f"m_{k}"], frames[y, 3].actual) for k in names} for y in TEST}
    m["trees_other_settings_3_years"] = {}
    for k in ["councils left out", *OTHER, "first year 2015"]:
        v = f[["i", "year"]].merge(kept[(kept.what == k) & (kept.h == 3)], on=["i", "year"], how="left").value.to_numpy()
        e = np.abs(v - f.actual)
        m["trees_other_settings_3_years"][k] = {"typical_error": round(float(e.mean()), 2), "gain": round(float(1 - e.mean() / err[best].mean()), 3)}

    # who is left out of the score, and what they would do to it
    lost = pd.concat(whole_test.values())
    lost = lost[~(lost.actual > 0)]
    short, gap, open_ = 0, 0, 0
    for y in TEST:
        now = past.y(y) > 0
        cannot = now & ~np.isfinite(past.y(y - 3) + past.y(y - 4) + past.y(y - 5))
        zero = past.none[:, [y - 3 - FIRST, y - 4 - FIRST, y - 5 - FIRST]].any(axis=1)
        open_, gap, short = open_ + int(now.sum()), gap + int((cannot & zero).sum()), short + int((cannot & ~zero).sum())
    m["left_out_3_years"] = {
        "forecasts": len(lost), "listed_with_no_child_in_reception": int(lost.none.sum()), "no_figure_in_the_count": int((~lost.none).sum()),
        "typical_error_if_counted_as_zero": round(float((err[PUBLISHED].sum() + lost.middle.sum()) / (len(f) + len(lost))), 2),
        "receptions_not_forecast": short + gap, "share_not_forecast": round((short + gap) / open_, 3), "of_these_a_0_in_the_three_years": gap, "of_these_too_new": short,
    }

    # where it works
    size = np.digitize(f.level, SIZES)
    edges = ["under 12", *(f"{a} to {b - 1}" for a, b in zip(SIZES, SIZES[1:])), f"{SIZES[-1]} or more"]
    m["by_size_3_years"] = [
        {"average_intake": edges[k], "forecasts": int((size == k).sum()), **miss(f.middle[size == k], f.actual[size == k]),
         "error_as_share": round(float(err[PUBLISHED][size == k].sum() / f.actual[size == k].sum()), 3), **{"inside": inside(f[size == k], f.actual[size == k])["inside"]}}
        for k in range(len(edges))
    ]
    fine = np.digitize(f.level, FINE)
    m["by_finer_size_3_years"] = [
        {"from": a, "to_below": b, "forecasts": int((fine == k).sum()), **miss(f.middle[fine == k], f.actual[fine == k]), **inside(f[fine == k], f.actual[fine == k])}
        for k, (a, b) in enumerate(zip((0, *FINE), (*FINE, None)))
    ]
    region = s.region.to_numpy()[f.i]
    m["by_region_3_years"] = {
        r: {"forecasts": int((region == r).sum()), **miss(f.middle[region == r], f.actual[region == r]),
            "average": miss(f.m_mean3[region == r], f.actual[region == r])["typical_error"], "last": miss(f.m_last[region == r], f.actual[region == r])["typical_error"],
            "trees": miss(f.m_trees[region == r], f.actual[region == r])["typical_error"], "inside": inside(f[region == r], f.actual[region == r])["inside"]}
        for r in sorted(set(region))
    }
    by = pd.DataFrame({"c": f.council, "n": 1, "share": (f.actual >= f.low.round()) & (f.actual <= f.high.round()), **{k: err[k] for k in names}}).groupby("c").agg(
        {"n": "size", "share": "mean", **{k: "mean" for k in names}})
    big = by[by.n >= 100]
    m["councils_3_years"] = {
        "councils": len(by), "average_beats_last_in": int((by.mean3 < by["last"]).sum()), "published_beats_average_in": int((by[PUBLISHED] < by.mean3).sum()),
        "half_births_beats_average_in": int((by.mean3_half_births < by.mean3).sum()), "trees_beat_published_in": int((by.trees < by[PUBLISHED]).sum()),
        "trees_beat_published_by_a_tenth_in": int((by.trees < 0.9 * by[PUBLISHED]).sum()), "with_100_forecasts": len(big),
        "inside_lowest_and_highest": [round(float(big.share.min()), 2), round(float(big.share.max()), 2)],
    }

    # the range
    m["range"] = {"wanted": 0.8, "by_year_3_years": {str(y): inside(frames[y, 3], frames[y, 3].actual) for y in TEST}}
    for h in HORIZONS:
        g = pd.concat([frames[y, h] for y in TEST])
        m["range"][f"years_ahead_{h}"] = inside(g, g.actual)
    for label, groups in (("size_only", (("size",),)), ("size_and_last_intake", (("size", "way"), ("size",)))):
        g = pd.concat([Ranges(groups).fit(known(past, y - 3, 3, recent=RECENT)).predict(frames[y, 3]) for y in TEST])
        m["range"][label + "_3_years"] = {**inside(g.reset_index(drop=True), f.actual), "middle_out_by": miss(g.middle, f.actual)["typical_error"]}
    # the middle with less in it, and with other settings
    one = [frames[y, 3].level * (lambda k: (k.actual / k.level).median())(known(past, y - 3, 3, recent=RECENT)) for y in TEST]
    m["average_times_one_number_for_all_3_years"] = miss(pd.concat(one), f.actual)
    m["middle_other_settings_3_years"] = {}
    for label, n in (("latest year only", 1), ("latest three years", 3)):
        g = pd.concat([Ranges().fit(known(past, y - 3, 3, recent=n)).predict(frames[y, 3]) for y in TEST])
        m["middle_other_settings_3_years"][label] = {**miss(g.middle, f.actual), "inside": inside(g.reset_index(drop=True), f.actual)["inside"]}
    out = []
    for y in TEST:
        train = known(past, y - 3, 3, recent=RECENT)
        for k in range(5):
            d = frames[y, 3]
            d = d[d.council % 5 == k]
            out.append(Ranges().fit(train[train.council % 5 != k]).predict(d).assign(actual=d.actual))
    out = pd.concat(out)
    m["range"]["councils_left_out_3_years"] = {**inside(out, out.actual), "middle_out_by": miss(out.middle, out.actual)["typical_error"]}

    # the forecasts
    base = past.rows(LAST, 1)
    ahead = pd.DataFrame({"urn": s.urn.to_numpy()[base.i], "average": base.level.round(1)})
    for h in HORIZONS:
        d = past.rows(LAST, h)
        r = Ranges().fit(known(past, LAST, h, recent=RECENT)).predict(d)
        assert (d.i == base.i).all() and r.low.notna().all()
        ahead[f"low{LAST + h}"], ahead[f"high{LAST + h}"] = r.low.round().astype(int), r.high.round().astype(int)
        ahead[f"mid{LAST + h}"] = r.middle.round().astype(int)
        ahead[f"cases{LAST + h}"], ahead[f"grouping{LAST + h}"] = r.cases.astype(int), r.grouping.astype(int)
        ahead[f"births{LAST + h}"] = d.births_wide.round(3)
    # past forecasts, for every school with a figure that January, a 0 too. A school with no forecast now keeps its past ones, so that anyone can work the scores out again
    then = {y: d[(d.actual > 0) | d.none].assign(urn=lambda x: s.urn.to_numpy()[x.i]).set_index("urn") for y, d in whole_test.items()}
    past_only = pd.DataFrame({"urn": np.setdiff1d(np.concatenate([d.index for d in then.values()]), ahead.urn)})
    for y, d in then.items():
        for a, b, places in (("was", "level", 1), ("wasmid", "middle", 1), ("waslow", "low", 0), ("washigh", "high", 0)):
            for t in (ahead, past_only):
                t[f"{a}{y}"] = t.urn.map(d[b].round(places))
    every = pd.concat([ahead, past_only])
    whole = [c for c in every if c.startswith(("low", "high", "mid", "cases", "grouping", "waslow", "washigh"))]
    every[whole] = every[whole].astype("Int64")
    every.sort_values("urn").to_csv(ROOT / "data/forecasts.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    total = {y: float(np.nansum(past.y(y))) for y in range(2012, 2027)}
    top = max(total, key=total.get)
    one = ahead.average.between(28, 32)
    born = pd.read_csv(ROOT / "results/births_england.csv").set_index("year").births
    is_open = ahead.urn.map(s.set_index("urn").status) == "Open"
    # the schools that the page and the council lists show, and why some have no forecast: one reason each, in the order the tool gives them
    three = slice(LAST - 2 - FIRST, LAST + 1 - FIRST)
    listed = ((past.y(LAST) > 0) | past.none[:, LAST - FIRST]) & (past.intake[:, three] > 0).any(axis=1)
    going, zero = (s.status != "Open").to_numpy(), past.none[:, three].any(axis=1)
    short = ~np.isfinite(past.intake[:, three]).all(axis=1)
    m["england"] = {
        "schools_with_a_forecast": int(is_open.sum()), "schools_listed": int(listed.sum()), "withheld": int((listed & (going | short)).sum()),
        "withheld_register_says_closed_or_closing": int((listed & going).sum()), "withheld_a_0_in_the_last_three_januaries": int((listed & ~going & zero).sum()),
        "of_these_a_0_in_2026": int((listed & ~going & past.none[:, LAST - FIRST]).sum()), "withheld_too_new": int((listed & ~going & ~zero & short).sum()),
        "schools_with_a_reception_2026": int((past.y(LAST) > 0).sum()),
        "children_2026": round(total[LAST]), "highest_year": top, "children_then": round(total[top]), "change_since": round(total[LAST] / total[top] - 1, 3),
        "average_intake_2026": round(float(np.nanmean(past.y(LAST))), 1),
        "births_behind_each_year_against_2026": {str(y): round(float(born[y - 5] / born[LAST - 5] - 1), 3) for y in range(2027, 2030)},
        "schools_averaging_28_to_32": int(one.sum()), "their_middle_range_2029": [round(float(ahead.low2029[one].median())), round(float(ahead.high2029[one].median()))],
        "their_middle_2029": round(float(ahead.mid2029[one].median())),
    }
    # births near schools for January 2029 against those behind the last three intakes, each school counted by its average intake
    of = ahead[is_open].assign(born=lambda d: d.births2029 * d.average)
    place = s.set_index("urn").loc[of.urn]
    for label in ("region", "council"):
        g = of.groupby(place[label].to_numpy())
        m[f"births_for_2029_by_{label}"] = {k: round(float(v - 1), 5) for k, v in (g.born.sum() / g.average.sum()).items()}
    m["births_for_2029_near_schools"] = {
        "england": round(float(of.born.sum() / of.average.sum() - 1), 5), "schools_with_fewer": round(float((of.births2029 < 1).mean()), 3),
    }
    (ROOT / "results/metrics.json").write_text(json.dumps(m, indent=1) + "\n")
    (ROOT / "data/how_good.json").write_text(json.dumps({k: m[k] for k in ("by_finer_size_3_years", "by_region_3_years")}, indent=1) + "\n")
    long = ("by_year_3_years", "by_size_3_years", "by_finer_size_3_years", "births_for_2029_by_council")  # in the file, too long to print
    print(json.dumps({k: v for k, v in m.items() if k not in long}))


if __name__ == "__main__":
    (ROOT / "results").mkdir(exist_ok=True)
    trees() if sys.argv[1:] == ["trees"] else main()
