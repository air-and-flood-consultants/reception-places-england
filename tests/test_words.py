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
LAST_YEAR = "better than last year's intake"
T = {h: M["test_2023_to_2026"][f"years_ahead_{h}"] for h in (1, 2, 3)}


def row(text, start):
    found = [v for v in text.splitlines() if v.replace("*", "").startswith(f"| {start} ")]
    assert found, start
    return [c.strip() for c in found[0].replace("*", "").strip("|").split("|")][1:]


def pct(v, places=0):
    return f"{v:.{places}%}"


def gain(g, words):
    return f"{pct(g['gain'], 1)} {words} (95% range {pct(g['range_95pct'][0], 1)} to {pct(g['range_95pct'][1], 1)})"


@pytest.mark.parametrize("k", NAMES)
def test_the_method_tables(k):
    e = {h: T[h][k]["typical_error"] for h in T}
    name = {"middle": NAMES["middle"] + " (published)", "trees": "Boosted trees (machine learning)"}.get(k, NAMES[k])
    assert row(README, name + (" |" if k in ("last", "mean3") else "")) == [f"{e[3]:.1f}", f"{T[3][k]['too_high_by']:.1f}", f"{e[1]:.1f}"]
    line = next(v for v in METHOD.splitlines() if v.startswith(f"| {NAMES[k]} | ") and v.count("|") == 7)
    assert line == f"| {NAMES[k]} | {e[1]:.2f} | {e[2]:.2f} | {e[3]:.2f} | {T[3][k]['too_high_by']:.2f} | {T[3][k]['within_5']:.0%} |"


def test_the_readme_findings():
    g, r, e, london = M["gain_over_best_simple_3_years"]["trees"], M["range"], M["england"], M["by_region_3_years"]["London"]
    a, c, left, t = M["gain_over_average_3_years"], M["councils_3_years"], M["left_out_3_years"], {k: v["typical_error"] for k, v in T[3].items() if k != "forecasts"}
    chosen, one = M["choice_2020_to_2022"]["years_ahead_3"], M["one_line_formula_3_years"]
    assert e["withheld"] == e["withheld_register_says_closed_or_closing"] + e["withheld_a_0_in_the_last_three_januaries"] + e["withheld_too_new"] == e["schools_listed"] - e["schools_with_a_forecast"]
    for words in (
        f"each of {e['schools_with_a_forecast']:,} state primary",
        f"We tested {T[3]['forecasts']:,} of them",
        f"{pct(r['years_ahead_3']['inside'])} of real intakes fell inside the range given three years before. It was built to hold {pct(r['wanted'])}.",
        f"about {r['years_ahead_3']['typical_width']:.0f} children on average",
        f"about 30 into reception, the typical range for January 2029 is {e['their_middle_range_2029'][0]} to {e['their_middle_range_2029'][1]}",
        f"The middle of the range was {t['middle']:.1f} children out",
        f"That is {gain(a['middle'], 'better than the plain average')}, and better in {c['published_beats_average_in']} of {c['councils']} councils and in all nine regions",
        f"It read {T[3]['middle']['too_high_by']:.1f} children too high for each school, against {T[3]['mean3']['too_high_by']:.1f} for the plain average",
        f"In the test the middle was {t['middle']:.1f} children out and the other {t['half_half']:.1f}",
        f"In the test that was {one['test_2023_to_2026']:.1f} children out, {pct(one['gain_of_the_middle_over_it']['gain'], 1)} behind the middle. "
        f"On 2020 to 2022 it was slightly ahead, {one['choice_2020_to_2022']:.2f} against {chosen['middle']['typical_error']:.2f}",
        f"had to be at least {pct(M['margin_set_before_the_test'])} better",
        f"It was {gain(g, 'better than the middle')}, and {pct(a['trees']['gain'], 1)} better than the plain average",
        f"overshoots: {t['mean3_births']:.1f} children out, against {t['mean3']:.1f} without births. Moving it by half the change gives {t['mean3_half_births']:.1f}, about {pct(a['mean3_half_births']['gain'])} better",
        f"the middle was {london['typical_error']:.1f} children out and {london['too_high_by']:.1f} too high. The plain average was {london['average']:.1f} out, and last year's intake again {london['last']:.1f}. "
        f"The range still held {pct(london['inside'])}",
        f"from {pct(r['by_year_3_years']['2023']['inside'])} for January 2023 to {pct(r['by_year_3_years']['2026']['inside'])} for January 2026",
        f"{left['forecasts']} forecasts could not be scored. For {left['no_figure_in_the_count']} the count had no figure by then",
        f"For {left['listed_with_no_child_in_reception']} the count listed the school with no child in reception",
        f"the error is {left['typical_error_if_counted_as_zero']:.1f} and not {t['middle']:.1f}",
        f"Another {pct(left['share_not_forecast'], 1)} of receptions could not be forecast",
        f"they add up to {pct(M['middles_added_up_against_real_3_years'], 1)} more children than came",
        f"for {e['withheld']} of the {e['schools_listed']:,} schools it lists. The register of 22 December 2026 has {e['withheld_register_says_closed_or_closing']} of them as closed or proposed to close. "
        f"Of the rest, {e['withheld_a_0_in_the_last_three_januaries']} had a 0 in one of the last three Januaries, {e['of_these_a_0_in_2026']} of them in January 2026, and {e['withheld_too_new']} are too new",
        "In the {} councils with 100 or more forecasts to test it held between {:.0%} and {:.0%}. In the other {} there".format(
            c["with_100_forecasts"], *c["inside_lowest_and_highest"], c["councils"] - c["with_100_forecasts"]),
    ):
        assert words in FLAT, words
    fine = {b["from"]: b for b in M["by_finer_size_3_years"]}
    assert f"It held {pct(fine[0]['inside'])} for schools that take fewer than 4 children, and {pct(fine[35]['inside'])} for averages from 35 to 39" in FLAT
    # matching on births too makes the middle about 1% better
    assert 0.005 < 1 - t["middle"] / r["size_and_last_intake_3_years"]["middle_out_by"] < 0.015
    assert len(M["by_region_3_years"]) == 9 and all(v["typical_error"] < min(v["average"], v["last"]) for v in M["by_region_3_years"].values())
    # "two of the three tie" on the years for choosing, and the third is behind
    two = [chosen[k]["typical_error"] for k in ("half_half", "middle")]
    assert abs(two[0] - two[1]) < 0.01 and chosen["mean3_half_births"]["typical_error"] > max(two) + 0.05
    # "mostly because the school had closed or merged"
    s = pd.read_csv(ROOT / "data/schools.csv.gz", low_memory=False)
    gone = [s.status[(s[[f"r{y - k}" for k in (3, 4, 5)]] > 0).all(axis=1) & s[f"r{y}"].isna()] for y in range(2023, 2027)]
    gone = pd.concat(gone)
    assert len(gone) == left["no_figure_in_the_count"] and (gone == "Closed").mean() > 0.9


def test_the_method_findings():
    c, g, one, rival = M["choice_2020_to_2022"], M["gain_over_best_simple_3_years"], M["gain_of_trees_1_year"], M["one_line_formula_3_years"]
    other = M["trees_other_settings_3_years"]
    small = [v["gain"] for k, v in other.items() if k != "councils left out"]
    last, e, left, r = M["gain_of_published_over_last_3_years"], M["england"], M["left_out_3_years"], M["range"]
    b = e["births_behind_each_year_against_2026"]
    a, k, t = M["gain_over_average_3_years"], M["councils_3_years"], {n: v["typical_error"] for n, v in T[3].items() if n != "forecasts"}
    was = {h: {n: v["typical_error"] for n, v in c[f"years_ahead_{h}"].items() if n != "forecasts"} for h in (1, 2, 3)}
    assert f"{was[3]['middle']:.2f}" == f"{was[3]['half_half']:.2f}" == "4.84" and 0 < was[3]["middle"] - was[3]["half_half"] < 0.01
    assert f"{c['years_ahead_3']['mean3']['typical_error']:.2f}" == f"{c['years_ahead_3']['last']['typical_error']:.2f}" == "4.99"
    for words in (
        "tied on 2020 to 2022, at 4.99 each",
        f"{c['years_ahead_1']['mean3']['typical_error']:.2f} against {c['years_ahead_1']['last']['typical_error']:.2f}",
        f"{T[3]['forecasts']:,} forecasts three years ahead",
        f"the best of the five in the test too, at {t['mean3']:.2f}",
        "both come to 4.84, and the second is ahead by less than 0.01",
        f"at {was[1]['middle']:.2f} against {was[1]['half_half']:.2f} and {was[2]['middle']:.2f} against {was[2]['half_half']:.2f}. In the test they score {t['middle']:.2f} and {t['half_half']:.2f}",
        f"made before the test scored {t['mean3']:.2f}",
        f"it is {rival['choice_2020_to_2022']:.2f} out on 2020 to 2022, better than the middle's {was[3]['middle']:.2f}. In the test it is {rival['test_2023_to_2026']:.2f} against {t['middle']:.2f}: "
        f"the middle is {gain(rival['gain_of_the_middle_over_it'], 'better')}. In London it is {rival['london_in_the_test']:.2f} against {M['by_region_3_years']['London']['typical_error']:.2f}",
        f"**The middle gains {gain(a['middle'], 'on the average of three**')}. It is better in {k['published_beats_average_in']} of {k['councils']} councils and in every region",
        f"**The trees gain {gain(g['trees'], 'on the middle**')}, and {pct(a['trees']['gain'], 1)} on the average of three ({pct(a['trees']['range_95pct'][0], 1)} to {pct(a['trees']['range_95pct'][1], 1)})",
        f"One year ahead they gain {pct(one['gain'], 1)} on the middle",
        f"gains {pct(g['line']['gain'], 1)} on the middle, and its 95% range, {pct(g['line']['range_95pct'][0], 1)} to {pct(g['line']['range_95pct'][1], 1)}, includes none",
        f"left out of the fit it is {pct(other['councils left out']['gain'], 1)}",
        f"between {pct(min(small), 1)} and {pct(max(small), 1)}",
        f"makes it worse, {t['mean3_births']:.2f} against {t['mean3']:.2f}. Moving it by half the change makes it {gain(a['mean3_half_births'], 'better')}, in {k['half_births_beats_average_in']} of {k['councils']} councils",
        f"in {k['average_beats_last_in']} of {k['councils']} councils. The middle is {gain(last, LAST_YEAR)}",
        f"{left['forecasts']} forecasts could not be scored. For {left['no_figure_in_the_count']} the count had no figure for the school by then. For {left['listed_with_no_child_in_reception']} it listed",
        f"is {left['typical_error_if_counted_as_zero']:.2f} and not {t['middle']:.2f}. Another {left['receptions_not_forecast']} receptions, {pct(left['share_not_forecast'], 1)}, could not be forecast: "
        f"{left['of_these_too_new']} were too new, and {left['of_these_a_0_in_the_three_years']} had a 0",
        f"add up to {pct(M['middles_added_up_against_real_3_years'], 1)} more children than came",
        f"every recent case, gives {M['average_times_one_number_for_all_3_years']['typical_error']:.2f}. With the latest year of errors only, the middle is "
        f"{M['middle_other_settings_3_years']['latest year only']['typical_error']:.2f} out, and with the latest three years {M['middle_other_settings_3_years']['latest three years']['typical_error']:.2f}. "
        f"With whole councils left out it is {r['councils_left_out_3_years']['middle_out_by']:.2f}",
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
        assert row(METHOD, r) == [f"{v['typical_error']:.2f}", f"{v['too_high_by']:.2f}", f"{v['average']:.2f}", f"{v['last']:.2f}", f"{v['trees']:.2f}", pct(v["inside"])], r
    for y, v in M["by_year_3_years"].items():
        lines = [x for x in METHOD.splitlines() if x.startswith(f"| {y} |")]
        assert lines[0] == f"| {y} | {v['middle']['typical_error']:.2f} | {v['middle']['too_high_by']:.2f} | {v['mean3']['typical_error']:.2f} | {v['last']['typical_error']:.2f} | {v['trees']['typical_error']:.2f} |"
        k = M["range"]["by_year_3_years"][y]
        assert lines[1] == f"| {y} | {pct(k['inside'])} | {pct(k['below'])} | {pct(k['above'])} | {k['typical_width']:.1f} |"
    for name, k in (("Size only", "size_only_3_years"), ("Size and last intake", "size_and_last_intake_3_years"), ("Size, last intake and births nearby (published)", "years_ahead_3")):
        v = M["range"][k]
        assert row(METHOD, name) == [pct(v["inside"]), f"{v['typical_width']:.1f}", f"{v['range_score']:.3f}", f"{v.get('middle_out_by', T[3]['middle']['typical_error']):.2f}"]
    for b in M["by_finer_size_3_years"]:
        name = "under 4" if b["from"] == 0 else f"{b['from']} to {(b['to_below'] or 0) - 1}"
        if any(v.startswith(f"| {name} |") for v in METHOD.splitlines()):
            assert row(METHOD, name) == [f"{b['forecasts']:,}", pct(b["inside"]), pct(b["below"]), pct(b["above"])]


def test_the_page_quotes_the_results():
    t = T[3]["middle"]
    for words in (f"<b>{pct(M['range']['years_ahead_3']['inside'])}</b>", f"<b>{t['typical_error']:.1f} children</b>", f"read {t['too_high_by']:.1f} too high",
                  f"reception at {M['england']['schools_with_a_forecast']:,} state", f"{pct(M['gain_over_average_3_years']['middle']['gain'], 1)} better than the plain average",
                  f"Machine learning was {pct(M['gain_over_best_simple_3_years']['trees']['gain'], 1)} better again", f"made the forecast {pct(M['gain_over_average_3_years']['mean3_half_births']['gain'])} better"):
        assert words in PAGE, words
    assert "at risk" not in PAGE.lower()


def test_the_page_can_reach_every_school():
    """The page's own search rule, repeated here: every word of the name and council must match, exact names come first, and 40 are listed."""
    from reception_places import tables, tool

    data = json.loads(PAGE[PAGE.index("const DATA=") + 11 : PAGE.index(";\nconst map=")].replace("<\\/", "</"))
    points, councils = data["points"], data["councils"]
    assert len(points) == len(tool._listed(tables.schools())) and all(len(q) == 13 for q in points)
    from reception_places.names import COUNCIL, NAME, ONLY_COUNCIL, level

    names = pd.Series([level(q[2]) for q in points])
    full = pd.Series([level(f"{q[2]} {councils[q[3]]}") for q in points])
    # the page levels names by the tool's own rules
    assert f"const RULES={json.dumps(NAME)},AREA={json.dumps(COUNCIL)},ONLY={json.dumps(ONLY_COUNCIL)};" in PAGE
    # typing the full name and council puts a school in the first group, and no such group is longer than the list
    assert full.value_counts().max() <= 40 and (names.isin(full).sum() == 0)
    # schools that share their name and council have different postcodes to choose by
    same = pd.DataFrame({"full": full, "postcode": [q[11] for q in points]})[full.duplicated(keep=False)]
    assert not same.duplicated().any()
