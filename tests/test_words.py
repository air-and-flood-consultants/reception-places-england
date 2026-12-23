"""Every number in the README, the METHOD and the page equals results/metrics.json."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from reception_places.model import SIMPLE

ROOT = Path(__file__).resolve().parents[1]
M = json.loads((ROOT / "results/metrics.json").read_text())
README, METHOD, PAGE = ((ROOT / f).read_text(encoding="utf-8") for f in ("README.md", "docs/METHOD.md", "docs/index.html"))
FLAT, FLAT_METHOD = (" ".join(t.split()) for t in (README, METHOD))
NAMES = {**SIMPLE, "line": "A weighted sum of all the readings", "trees": "Boosted trees"}
T = {h: M["test_2023_to_2026"][f"years_ahead_{h}"] for h in (1, 2, 3)}


def row(text, start):
    found = [v for v in text.splitlines() if v.replace("*", "").startswith(f"| {start} ")]
    assert found, start
    return [c.strip() for c in found[0].replace("*", "").strip("|").split("|")][1:]


def pct(v, places=0):
    return f"{v:.{places}%}"


@pytest.mark.parametrize("k", NAMES)
def test_the_method_tables(k):
    e = {h: T[h][k]["typical_error"] for h in T}
    name = {"mean3": "Average of the last three intakes (published)", "trees": "Boosted trees (machine learning)"}.get(k, NAMES[k])
    assert row(README, name) == [f"{e[3]:.1f}", f"{T[3][k]['too_high_by']:.1f}", f"{e[1]:.1f}"]
    line = next(v for v in METHOD.splitlines() if v.startswith(f"| {NAMES[k]} | ") and v.count("|") == 7)
    assert line == f"| {NAMES[k]} | {e[1]:.2f} | {e[2]:.2f} | {e[3]:.2f} | {T[3][k]['too_high_by']:.2f} | {T[3][k]['within_5']:.0%} |"


def test_the_readme_findings():
    g, r, e, london = M["gain_over_best_simple_3_years"]["trees"], M["range"], M["england"], M["by_region_3_years"]["London"]
    for words in (
        f"each of {e['schools_with_a_forecast']:,} state primary",
        f"We tested {T[3]['forecasts']:,} of them",
        f"{pct(r['years_ahead_3']['inside'])} of real intakes fell inside the range given three years before. It was built to hold {pct(r['wanted'])}.",
        f"about {r['years_ahead_3']['typical_width']:.0f} children on average",
        f"about 30, the middle range for January 2029 is {e['their_middle_range_2029'][0]} to {e['their_middle_range_2029'][1]}",
        f"had to be at least {pct(M['margin_set_before_the_test'])} better",
        f"It was {pct(g['gain'], 1)} better (95% range {pct(g['range_95pct'][0], 1)} to {pct(g['range_95pct'][1], 1)})",
        f"it was {T[3]['mean3']['too_high_by']:.1f} children too high for each school",
        f"{T[3]['mean3_births']['typical_error']:.1f} children out, against {T[3]['mean3']['typical_error']:.1f}",
        f"the average was {london['typical_error']:.1f} children out and {london['too_high_by']:.1f} too high, and simply repeating last year's intake did better, at {london['last']:.1f}. "
        f"The range still held {pct(london['inside'])}",
        f"from {pct(r['by_year_3_years']['2023']['inside'])} for January 2023 to {pct(r['by_year_3_years']['2026']['inside'])} for January 2026",
        f"{M['left_out_3_years']['no_reception_by_then']} forecasts were for schools with no reception by the time",
        f"the error is {M['left_out_3_years']['typical_error_if_counted_as_zero']:.1f} and not {T[3]['mean3']['typical_error']:.1f}",
        f"Another {pct(M['left_out_3_years']['share_too_new'], 1)} of receptions were too new",
        f"for {e['withheld_too_new']} schools with too short a history, and for {e['withheld_register_says_closed_or_closing']} that the register",
        "By council it held between {:.0%} and {:.0%}".format(*M["councils_3_years"]["inside_lowest_and_highest"]),
    ):
        assert words in FLAT, words
    fine = {b["from"]: b for b in M["by_finer_size_3_years"]}
    assert f"It held {pct(fine[0]['inside'])} for schools that take fewer than 4 children, and {pct(fine[35]['inside'])} for averages from 35 to 39" in FLAT
    # births: a wider range, and a score about 1% better
    a, b = r["size_and_last_intake_3_years"], r["years_ahead_3"]
    assert b["typical_width"] >= a["typical_width"] and 0.005 < 1 - b["range_score"] / a["range_score"] < 0.0149
    assert london["last"] < london["typical_error"] and T[3]["trees"]["too_high_by"] < 0.6


def test_the_method_findings():
    c, g, one = M["choice_2020_to_2022"], M["gain_over_best_simple_3_years"], M["gain_of_trees_1_year"]
    other = M["trees_other_settings_3_years"]
    small = [v["gain"] for k, v in other.items() if k != "councils left out"]
    last, e, left, r = M["gain_of_published_over_last_3_years"], M["england"], M["left_out_3_years"], M["range"]
    b = e["births_behind_each_year_against_2026"]
    assert f"{c['years_ahead_3']['mean3']['typical_error']:.2f}" == f"{c['years_ahead_3']['last']['typical_error']:.2f}" == "4.99"
    for words in (
        "tied on 2020 to 2022, at 4.99 each",
        f"{c['years_ahead_1']['mean3']['typical_error']:.2f} against {c['years_ahead_1']['last']['typical_error']:.2f}",
        f"{T[3]['forecasts']:,} forecasts three years ahead",
        f"gain {pct(g['trees']['gain'], 1)} on the average of three** (95% range {pct(g['trees']['range_95pct'][0], 1)} to {pct(g['trees']['range_95pct'][1], 1)}",
        f"One year ahead they gain {pct(one['gain'], 1)}",
        f"gains {pct(g['line']['gain'], 1)}. The trees gain {pct(M['gain_of_trees_over_line_3_years']['gain'], 1)} on it",
        f"left out of the fit it is {pct(other['councils left out']['gain'], 1)}",
        f"between {pct(min(small), 1)} and {pct(max(small), 1)}",
        f"only {pct(last['gain'], 1)} better than last year's intake** (95% range {pct(last['range_95pct'][0], 1)} to {pct(last['range_95pct'][1], 1)}), and better in "
        f"{M['councils_3_years']['average_beats_last_in']} of {M['councils_3_years']['councils']} councils",
        f"{left['no_reception_by_then']} forecasts were for schools with no reception by then",
        f"is {left['typical_error_if_counted_as_zero']:.2f} and not {T[3]['mean3']['typical_error']:.2f}. Another {left['too_new_to_forecast']} receptions, {pct(left['share_too_new'], 1)},",
        f"One year ahead {pct(r['years_ahead_1']['inside'])} fell inside, with a width of {r['years_ahead_1']['typical_width']:.1f}",
        f"three years ahead, it is still {pct(r['councils_left_out_3_years']['inside'])}",
        f"January 2027 are {pct(b['2027'], 1)} more than those behind January 2026. For January 2028 they are {pct(-b['2028'], 1)} fewer, and for January 2029 {pct(-b['2029'], 1)} fewer",
        f"{e['children_2026']:,} children in reception in January 2026, {pct(-e['change_since'])} fewer than in January {e['highest_year']}",
    ):
        assert words in FLAT_METHOD, words
    s = pd.read_csv(ROOT / "data/schools.csv.gz", usecols=["urn"])
    assert f"That made {len(s):,} schools" in FLAT_METHOD
    d = np.percentile(pd.read_csv(ROOT / "data/births.csv.gz", usecols=["wide_m"]).wide_m, [10, 50, 90]) / 1000
    assert f"about {d[0]:.1f} km for the tenth of schools with the shortest distance, {d[1]:.1f} km for the middle school and 10 km or more" in FLAT_METHOD and d[2] >= 10


def test_births_near_schools():
    near, region, council = M["births_for_2029_near_schools"], M["births_for_2029_by_region"], M["births_for_2029_by_council"]
    assert f"are {pct(-near['england'])} fewer across England than" in FLAT
    assert f"They are {pct(-region['London'])} fewer in London and {pct(-region['South West'])} fewer in the South West. In Leeds they are {pct(-council['Leeds'])} fewer, and in Bradford next door {pct(council['Bradford'])} more" in FLAT
    low, high = min(region, key=region.get), max(region, key=region.get)
    assert f"it gives {pct(-near['england'], 1)} fewer for England. By region it runs from {pct(-region[low], 1)} fewer in the {low} to {pct(-region[high], 1)} fewer in the {high}. {pct(near['schools_with_fewer'])} of schools" in FLAT_METHOD


def test_the_smaller_tables():
    for r, v in M["by_region_3_years"].items():
        assert row(METHOD, r) == [f"{v['typical_error']:.2f}", f"{v['too_high_by']:.2f}", f"{v['last']:.2f}", f"{v['trees']:.2f}", pct(v["inside"])], r
    for y, v in M["by_year_3_years"].items():
        lines = [x for x in METHOD.splitlines() if x.startswith(f"| {y} |")]
        assert lines[0] == f"| {y} | {v['mean3']['typical_error']:.2f} | {v['mean3']['too_high_by']:.2f} | {v['last']['typical_error']:.2f} | {v['trees']['typical_error']:.2f} |"
        k = M["range"]["by_year_3_years"][y]
        assert lines[1] == f"| {y} | {pct(k['inside'])} | {pct(k['below'])} | {pct(k['above'])} | {k['typical_width']:.1f} |"
    for name, k in (("Size only", "size_only_3_years"), ("Size and last intake", "size_and_last_intake_3_years"), ("Size, last intake and births nearby (published)", "years_ahead_3")):
        v = M["range"][k]
        assert row(METHOD, name) == [pct(v["inside"]), f"{v['typical_width']:.1f}", f"{v['range_score']:.3f}"]
    for b in M["by_finer_size_3_years"]:
        name = "under 4" if b["from"] == 0 else f"{b['from']} to {(b['to_below'] or 0) - 1}"
        if any(v.startswith(f"| {name} |") for v in METHOD.splitlines()):
            assert row(METHOD, name) == [f"{b['forecasts']:,}", pct(b["inside"]), pct(b["below"]), pct(b["above"])]


def test_the_page_quotes_the_results():
    t = T[3]["mean3"]
    for words in (f"<b>{pct(M['range']['years_ahead_3']['inside'])}</b>", f"<b>{t['typical_error']:.1f} children</b>", f"read {t['too_high_by']:.1f} too high",
                  f"reception at {M['england']['schools_with_a_forecast']:,} state", f"{pct(M['gain_over_best_simple_3_years']['trees']['gain'], 1)} better than the simple average"):
        assert words in PAGE, words
    assert "at risk" not in PAGE.lower()
