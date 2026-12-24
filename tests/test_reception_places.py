import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from reception_places import cli, tables, tool
from reception_places.model import LEAST, SIMPLE, SIZES, Line, Ranges, simple

ROOT = Path(__file__).resolve().parents[1]


def metrics():
    return json.loads((ROOT / "results/metrics.json").read_text())


@pytest.fixture(scope="module")
def past():
    pytest.importorskip("scipy")
    from reception_places.model import Past

    return Past(*(pd.read_csv(ROOT / f"data/{k}.csv.gz", low_memory=False) for k in ("schools", "births")))


# --- the tables


def test_the_school_table_is_whole():
    s = tables.schools()
    assert s.urn.is_unique and len(s) > 16_000 and s.council.nunique() > 145
    assert not {"head", "headfirstname", "headlastname", "email", "telephone"} & {c.lower() for c in s.columns}
    v = s[[f"r{y}" for y in tool.YEARS]].to_numpy()
    assert ((v == 0) | (v >= 1) | np.isnan(v)).all() and np.nanmax(v) < 400
    assert 40 <= (v[:, -1] == 0).sum() < 100  # in the count of January 2026 with no child in reception
    assert 560_000 < np.nansum(v[:, -1]) < 575_000  # January 2026
    old = s.before.dropna().str.split().explode()
    assert old.is_unique and not set(old.astype(int)) & set(s.urn)


def test_every_school_is_placed_in_england():
    s = tables.schools()
    assert all(tables.in_england(e, n) for e, n in zip(s.e, s.n))


def test_every_forecast_is_a_range_in_order():
    s = tables.schools()
    s = s[s.average.notna()]
    for y in tool.AHEAD:
        assert (s[f"low{y}"] < s[f"high{y}"]).all() and (s[f"low{y}"] >= 0).all() and (s[f"cases{y}"] >= LEAST).all()
        assert ((s[f"low{y}"] <= s[f"mid{y}"]) & (s[f"mid{y}"] <= s[f"high{y}"])).all()
    assert np.allclose(s.average, s[["r2024", "r2025", "r2026"]].mean(axis=1), atol=0.11)


# --- the method


def test_a_forecast_uses_nothing_later(past):
    """Change every count after January 2020 and every birth after June 2018: a forecast from January 2020 must not move."""
    import copy

    before = past.rows(2020, 3).drop(columns="actual")
    later = copy.deepcopy(past)
    later.intake[:, 2021 - 2012 :] = 999
    later.nursery[:, 2021 - 2012 :] = 999
    later.near[:, 2019 - later.first_birth :] = 999
    later.wide[:, 2019 - later.first_birth :] = 999
    pd.testing.assert_frame_equal(before, later.rows(2020, 3).drop(columns="actual"))


def test_the_distance_births_are_counted_over_uses_only_early_births():
    """The oldest forecasts that anything is fitted on are from January 2014, when births to June 2012 were the latest."""
    import sys

    pytest.importorskip("scipy")
    sys.path.insert(0, str(ROOT / "scripts"))
    from build_data import REACH_YEARS

    assert max(REACH_YEARS) <= 2014 - 2


def test_a_zero_is_never_the_start_of_a_forecast_or_scored(past):
    from reception_places.model import known

    assert past.none.sum() > 500 and np.isnan(past.intake[past.none]).all()
    for o in (2020, 2023):
        i = past.rows(o, 3).i
        assert not past.none[i][:, [o - 2012, o - 2013, o - 2014]].any()
    assert (known(past, 2023, 3).actual > 0).all()


def test_only_known_outcomes_teach_the_range(past):
    from reception_places.model import known

    d = known(past, 2020, 3, recent=2)
    assert set(d.start) == {2016, 2017} and (d.start + 3).max() <= 2020


def test_the_births_editions_were_out_in_time():
    """Three years ahead needs births to June two years before the forecast. Each edition was out by the June when that year's school count came out."""
    import sys

    pytest.importorskip("requests")
    sys.path.insert(0, str(ROOT / "scripts"))
    from fetch_births import EDITIONS

    out = {}
    for _, years, day in EDITIONS.values():
        a, *b = re.findall(r"\d{4}", years)
        out.update({y: day for y in range(int(a), int((b or [a])[0]) + 1)})
    for made in range(2020, 2027):
        assert out[made - 2] <= f"{made}-06-30"


def small():
    return pd.DataFrame({"level": [30.0, 60.0], "now": [28.0, 60.0], "back2": [32.0, 60.0], "births_step": [0.9, 1.1], "births_wide": [0.8, 1.0], "r0": [28 / 30, 1.0]})


def test_the_simple_methods_do_what_they_say():
    p = simple(small(), 3)
    assert {*p, "middle"} == set(SIMPLE)
    assert p["half_half"].tolist() == [29, 60] and np.allclose(p["mean3_half_births"], [27, 60])
    assert p["last"].tolist() == [28, 60] and p["mean3"].tolist() == [30, 60]
    assert p["trend"].tolist() == [22, 60] and np.allclose(p["last_births"], [25.2, 66]) and np.allclose(p["mean3_births"], [24, 60])


def test_a_range_is_what_became_of_earlier_schools():
    rng = np.random.default_rng(0)
    n = 20_000
    level = rng.uniform(5, 90, n)
    d = pd.DataFrame({"level": level, "r0": rng.uniform(0.8, 1.2, n), "births_wide": rng.uniform(0.8, 1.2, n), "actual": level * rng.uniform(0.5, 1.5, n)})
    r = Ranges().fit(d).predict(d)
    assert np.allclose(r.low / level, 0.6, atol=0.08) and np.allclose(r.high / level, 1.4, atol=0.08)
    assert np.allclose(r.middle / level, 1.0, atol=0.12) and (d.actual > r.middle).mean() == pytest.approx(0.5, abs=0.01)
    assert r.cases.min() >= LEAST and ((d.actual >= r.low) & (d.actual <= r.high)).mean() == pytest.approx(0.8, abs=0.01)
    few = Ranges().fit(d.head(300)).predict(d)
    assert set(few.grouping.dropna()) <= {1, 2}  # too few cases for the finest groups, so it falls back


def test_the_weighted_sum_finds_known_weights():
    rng = np.random.default_rng(1)
    n = 5000
    level = rng.uniform(20, 60, n)
    now = level * rng.uniform(0.8, 1.2, n)
    d = pd.DataFrame({"level": level, "now": now, "back2": level * rng.uniform(0.8, 1.2, n)})
    for c in ("births_near", "births_wide", "around_change", "council_births", "council_change"):
        d[c] = rng.uniform(0.9, 1.1, n)
    d["actual"] = 0.7 * now + 0.3 * level + rng.laplace(0, 0.5, n)
    assert np.allclose(Line().fit(d).b[:3], [0.7, 0.3, 0], atol=0.03)


def test_the_published_error_can_be_worked_out_from_the_table():
    """Recomputed from the published table, not read from metrics.json."""
    s, miss, plain, held, n, zeros = tables.schools(), 0, 0, 0, 0, 0
    for y in tool.CHECKED:
        d = s[s[f"was{y}"].notna()]
        assert np.allclose(d[f"was{y}"], d[[f"r{y - k}" for k in (3, 4, 5)]].mean(axis=1), atol=0.06)
        zeros += (d[f"r{y}"] == 0).sum()
        d = d[d[f"r{y}"] > 0]
        miss += (d[f"wasmid{y}"] - d[f"r{y}"]).abs().sum()
        plain += (d[f"was{y}"] - d[f"r{y}"]).abs().sum()
        held += ((d[f"r{y}"] >= d[f"waslow{y}"]) & (d[f"r{y}"] <= d[f"washigh{y}"])).sum()
        n += len(d)
    m = metrics()
    t = m["test_2023_to_2026"]["years_ahead_3"]
    assert zeros == m["left_out_3_years"]["listed_with_no_child_in_reception"] > 50
    assert n == t["forecasts"] and miss / n == pytest.approx(t["middle"]["typical_error"], abs=0.02)
    assert plain / n == pytest.approx(t["mean3"]["typical_error"], abs=0.02)
    assert held / n == pytest.approx(m["range"]["years_ahead_3"]["inside"], abs=0.002)


def test_the_rule_was_kept():
    m = metrics()
    t = m["test_2023_to_2026"]["years_ahead_3"]
    best = min(SIMPLE, key=lambda k: t[k]["typical_error"])
    c = m["choice_2020_to_2022"]
    assert best == m["best_simple_in_the_test"] == m["published"]
    # the published one was added after the test was seen. On the years kept for choosing it ties with one other three years ahead, and is best one and two years ahead
    three = {k: c["years_ahead_3"][k]["typical_error"] for k in SIMPLE}
    assert m["best_simple_2020_to_2022"] == min(three, key=three.get) == "half_half" and three["middle"] - three["half_half"] < 0.01
    assert all(min(SIMPLE, key=lambda k: c[f"years_ahead_{h}"][k]["typical_error"]) == "middle" for h in (1, 2))
    assert m["best_simple_in_the_test_of_those_tried_first"] == "mean3" and m["gain_over_average_3_years"]["trees"]["gain"] < m["margin_set_before_the_test"]
    assert m["trees_pass_the_margin"] is (m["gain_over_best_simple_3_years"]["trees"]["gain"] >= m["margin_set_before_the_test"]) is False


# --- the tool


def some_school():
    s = tables.schools()
    return s[s.average.notna() & (s.status == "Open") & s.postcode.notna() & s.before.notna()].iloc[0]


def test_find_a_school_by_number_old_number_postcode_or_name():
    a = tool.school("SE1 6HR")
    assert a["council"] == "Southwark"
    assert tool.school("se16hr")["urn"] == a["urn"] and tool.school(str(a["urn"]))["school"] == a["school"]
    r = some_school()
    assert tool.school(r.before.split()[0])["urn"] == r.urn
    many = tool.school("St Mary")
    assert many["matches"] > 100 and len(many["choose_one"]) == 20


def found(query, council=None):
    """The answer to a name, without the forecast: one number, or how many match and the first of them."""
    r = tool.school(query, council)
    return (r["matches"], [v["urn"] for v in r["choose_one"]]) if "choose_one" in r else (1, [r["urn"]])


def other_ways(name):
    """The same name as other people write it."""
    import re

    out = {name.replace(".", ""), name.replace("'", "\u2019"), name.replace("'", ""), name.replace(",", ""), name.upper(), name.replace("-", " ")}
    out |= {re.sub(r"\bSt\.? ", v, name) for v in ("St ", "St. ", "Saint ")}
    out |= {name.replace(" & ", " and "), name.replace(" and ", " & ")}
    out |= {re.sub(r"\b(CofE|C of E|Church of England)\b", v, name) for v in ("CofE", "C of E", "C.E.", "Church of England")}
    out |= {re.sub(r"\b(RC|Roman Catholic)\b", v, name) for v in ("RC", "R.C.", "Roman Catholic", "Catholic")}
    return sorted(out - {name})


def test_every_way_of_writing_a_name_is_levelled_to_the_same():
    from reception_places.names import level

    for name in tables.schools().name.unique():
        assert {level(v) for v in other_ways(name)} <= {level(name)}, name


def test_a_stop_or_an_and_sign_does_not_change_the_answer():
    n = tables.schools().name
    some = [g.iloc[k] for p in (r"\bSt\. ", r"\bSt ", " & ", " and ", r"C\.E\.", "CofE", "Church of England", r"\bRC\b", "-", ",") for g in [n[n.str.contains(p)]] for k in (0, len(g) // 2, -1)]
    for name in some:
        assert {str(found(v)) for v in other_ways(name)} == {str(found(name))}, name
    # one school in Blackpool is written with the stop, and ten more without
    assert found("St. Bernadette's Catholic Primary School")[0] >= 11
    assert found("St. Mary's", "Southwark") == found("St Mary's", "Southwark")


def test_councils_as_people_write_them():
    s = tables.schools()
    for c in s.council.unique():
        for v in (c, c.upper(), c.replace(" and ", " & "), c.replace(".", ""), c.replace("-", " "), c.replace(",", ""), f"{c} Council"):
            assert tool._council(v) == c, v
    for v, c in {
        "St Helens": "St. Helens", "Saint Helens": "St. Helens", "Hammersmith & Fulham": "Hammersmith and Fulham", "London Borough of Camden": "Camden", "Royal Borough of Greenwich": "Greenwich",
        "The Royal Borough of Kensington & Chelsea": "Kensington and Chelsea", "Southwark Council": "Southwark", "Leeds City Council": "Leeds", "Durham County Council": "County Durham", "Durham": "County Durham",
        "Bristol": "Bristol, City of", "City of Bristol": "Bristol, City of", "Herefordshire": "Herefordshire, County of", "City of York Council": "York", "City of London": "City of London", "City of London Corporation": "City of London",
        "City of Bradford Metropolitan District Council": "Bradford", "Council of the Isles of Scilly": "Isles of Scilly", "Metropolitan Borough of Wirral": "Wirral",
    }.items():
        assert tool._council(v) == c, v
    for v, says in {"London": "London is 33 councils", "Hull": r"Did you mean Kingston upon Hull, City of\?$","Council": "no council called Council", " ": "Give the name", "Cumbria": "no council called Cumbria", "Kingston": "Kingston upon Thames"}.items():
        with pytest.raises(tool.NotFound, match=says):
            tool._council(v)
    with pytest.raises(tool.NotFound, match="in Camden"):
        tool.school("Hogwarts", "London Borough of Camden")


CHURCH = r"\b(?:CofE|C of E|C\.E\.|CE|Church of England|RC|R\.C\.|Roman Catholic|Catholic)\b\.?"


def church_schools():
    """Every school with a church in its name, and the name as people say it, without those words."""
    s = tables.schools()
    d = s[s.name.str.contains(CHURCH)]
    d = d.assign(typed=d.name.str.replace(CHURCH, " ", regex=True).str.split().str.join(" "))
    return d[d.typed.str.len() > 8]


def test_a_church_school_is_found_without_the_words_catholic_or_cofe():
    from reception_places.names import level, level_council

    d = church_schools()
    assert len(d) > 5_500
    n = tool._levelled()
    name = {r.row: r.name for r in n}

    def reached(i, typed, among, one=False):
        """In the list, or counted beside the school that has exactly that name."""
        found, more = tool._find(among, typed, one)
        return i in found or (more > 0 and all(w in name[i] for w in level(typed).split()))

    schools_of = {}
    for r in n:
        schools_of.setdefault(r.council, []).append(r)
    for council, group in d.groupby("council"):
        here = schools_of[level_council(council)]
        assert not [(council, v) for i, v in group.typed.items() if not reached(i, v, here, True)]
    assert not [v for i, v in d.typed.iloc[::60].items() if not reached(i, v, n)]


def test_the_same_through_the_tool_itself(capsys):
    for typed, council in (("St Joseph's Primary School", "Birmingham"), ("St Peter's Primary School", "Southwark"), ("St Mary's Primary School", "Camden")):
        r = tool.school(typed, council)
        rows = r.get("choose_one", [r])
        assert all(v["council"] == council for v in rows) and any("Catholic" in v["school"] or "Church of England" in v["school"] or "CofE" in v["school"] for v in rows)
    for typed in ("St Joseph's Primary School", "St Paul's Primary School"):
        r = tool.school(typed)
        assert r["school"] == typed and r["other_schools_with_all_these_words"] > 50
        assert cli.main(["school", typed]) == 0
        first = capsys.readouterr().out.splitlines()[0]
        assert first.startswith(f"{r['other_schools_with_all_these_words']} other schools have all these words")
        assert "other_schools_with_all_these_words" not in tool.school(str(r["urn"]))


def test_words_of_the_name_and_the_council_together():
    r = tool.school("St Joseph's Primary School Birmingham")
    assert r["matches"] > 1 and all(v["council"] == "Birmingham" for v in r["choose_one"])
    # one school has exactly the name and council typed, and one more there has all those words
    r = tool.school("St Michael's Primary School East Sussex")
    assert r["council"] == "East Sussex" and r["other_schools_with_all_these_words"] >= 1
    assert {v["council"] for v in tool.school("City of York")["choose_one"]} == {"York"}
    a = tool.school("SE1 6HR")
    assert tool.school(f"{a['school'].split()[0]} se16hr")["urn"] == a["urn"]
    # with a council given, its own name does not stand in for a word when a school there has them all in its name
    r = tool.school("Southwark Park", "Southwark")
    assert all("southwark" in v["school"].lower() and "park" in v["school"].lower() for v in r.get("choose_one", [r]))
    with pytest.raises(tool.NotFound, match="Try fewer words"):
        tool.school("St Joseph's Hogwarts", "Birmingham")
    with pytest.raises(tool.NotFound, match="No school"):
        tool.school("Council")


def test_an_answer_gives_the_range_its_past_and_its_limits():
    r = tool.school(str(some_school().urn))
    assert set(r["forecast"]) == {2027, 2028, 2029}
    f = r["forecast"][2029]
    assert f["likely_range"][0] <= f["middle"] <= f["likely_range"][1] and f["likely_range"][0] < f["likely_range"][1] and f["earlier_schools_behind_it"] >= LEAST and f["started"] == "September 2028"
    for p in r["past_forecasts_three_years_ahead"]:
        assert p["inside"] == (p["range_then"][0] <= p["came"] <= p["range_then"][1]) and p["came"] == r["reception_in_january"][p["january"]]
    assert "new homes" in r["note"] and "1 in 5" in r["note"]


def test_no_forecast_and_the_reason():
    s = tables.schools()
    closed = s[s["r2026"].isna()].iloc[0]
    a = tool.school(str(closed.urn))
    assert a["forecast"] is None and "no figure for reception in January 2026" in a["why_no_forecast"]
    three = s[["r2024", "r2025", "r2026"]]
    new = s[(s["r2026"] > 0) & three.isna().any(axis=1) & ~(three == 0).any(axis=1) & (s.status == "Open")].iloc[0]
    assert "fewer than three Januaries" in tool.school(str(new.urn))["why_no_forecast"]
    going = s[s["r2026"].notna() & (s.status != "Open")].iloc[0]
    assert "register" in tool.school(str(going.urn))["why_no_forecast"]


def test_a_year_with_no_child_is_shown_as_0_and_given_as_the_reason():
    s = tables.schools()
    years = ["r2024", "r2025", "r2026"]
    d = s[(s[years] == 0).any(axis=1) & (s.status == "Open")]
    assert len(d) > 60
    for u in d.urn:
        r = tool.school(str(u))
        zero = [y for y in (2024, 2025, 2026) if r["reception_in_january"].get(y) == 0]
        assert zero and all(f"{y}" in r["why_no_forecast"] for y in zero) and "no child in its reception" in r["why_no_forecast"] and "too short" not in r["why_no_forecast"]
    r = tool.school("139562")  # 30, 30, 0, 23, 25 in 2022 to 2026
    assert r["reception_in_january"][2024] == 0 and r["forecast"] is None
    then = {p["january"]: p for p in r["past_forecasts_three_years_ahead"]}
    assert then[2024]["came"] == 0 and then[2024]["inside"] is False
    # the count of 2026 shows nobody: still listed by its council, unless it gave its reception up long ago
    now = s[(s.r2026 == 0) & (s.status == "Open") & (s.r2025 > 0)].iloc[0]
    row = next(v for v in tool.council(now.council)["in_alphabetical_order"] if v["urn"] == now.urn)
    assert row["forecast"] is None and "January 2026" in row["why_no_forecast"]
    old = s[(s.r2026 == 0) & ~(s[years] > 0).any(axis=1)].iloc[0]
    assert old.urn not in {v["urn"] for v in tool.council(old.council)["in_alphabetical_order"]}

@pytest.mark.parametrize("query, says", [
    ("", "Give a school"), ("a", "Give a school"), ("Hogwarts", "No school in the table matches"), ("SE1", "postcode district"), ("PE13", "postcode district"),
    ("SW1A 1AA", "schools' own postcodes"), ("999999", "No school in the table matches"),
])
def test_what_cannot_be_answered_is_refused_in_words(query, says):
    with pytest.raises(tool.NotFound, match=says):
        tool.school(query)


@pytest.mark.parametrize("spot", [(51.48, -3.18), (55.95, -3.19), (325000, 674000), (float("nan"), 1), (100, 100), (-0.1, 51.5), (54.6, -5.93)])
def test_places_outside_england_are_refused(spot):
    with pytest.raises(tool.NotFound, match="not in England"):
        tool.near(*spot)


def test_near_a_spot():
    a = tool.near(51.4971, -0.1040, 1)
    assert abs(a["easting"] - 531700) < 60 and abs(a["northing"] - 179270) < 60
    assert tool.near(a["easting"], a["northing"], 1)["schools"] == a["schools"] > 3
    d = [r["km_away"] for r in a["nearest_first"]]
    assert d == sorted(d) and d[-1] <= 1
    with pytest.raises(tool.NotFound, match="The nearest is .* km away"):
        tool.near(55.33, -2.45, 1)  # open country in Northumberland
    for km in (0, -1, 11, float("nan")):
        with pytest.raises(tool.NotFound, match="at most 10 km"):
            tool.near(51.5, -0.1, km)


def test_a_council_is_in_alphabetical_order_and_adds_up():
    r = tool.council("southwark")
    names = [v["school"] for v in r["in_alphabetical_order"]]
    assert names == sorted(names) and len(names) == r["schools"] > 60
    assert sum(v["reception_in_january"][2026] for v in r["in_alphabetical_order"]) == r["children_in_reception"][2026]
    with pytest.raises(tool.NotFound, match="Kingston upon Hull"):
        tool.council("Hull")
    with pytest.raises(tool.NotFound, match="no council called Cardiff in the table"):
        tool.council("Cardiff")


def test_no_answer_labels_a_school():
    words = json.dumps([tool.council("Southwark"), tool.school("SE1 6HR")]).lower() + (ROOT / "README.md").read_text().lower().replace("no school is called at risk", "")
    assert "at risk" not in words and "should close" not in words


def test_the_spreadsheet_carries_its_warning_in_every_row(tmp_path, capsys):
    f = tmp_path / "southwark.csv"
    assert cli.main(["council", "Southwark", "--csv", str(f)]) == 0
    d = pd.read_csv(f, encoding="utf-8-sig")
    assert d.caution.str.contains("8 in 10").all() and len(d) == tool.council("Southwark")["schools"]
    blank = d[d.likely_low_january_2029.isna()]
    assert blank.no_forecast_because.notna().all()
    assert cli.main(["council", "Southwark", "--csv", str(tmp_path / "missing" / "a.csv")]) == 1
    said = capsys.readouterr().err
    assert "Could not write" in said and "None" not in said and "directory" in said


def test_command_line(capsys):
    assert cli.main(["school", "SE1 6HR"]) == 0
    out = capsys.readouterr().out
    assert "January 2029" in out and "What this method would have said" in out and out.index("likely to be in reception") < out.index("The average of its last three") and ", middle " in out
    assert cli.main(["school", "SE1 6HR", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["council"] == "Southwark"
    assert cli.main(["council", "Leeds"]) == 0 and "not a ranking" in capsys.readouterr().out
    assert cli.main(["near", "51.4971", "-0.1040"]) == 0 and "straight line" in capsys.readouterr().out
    assert cli.main(["council", "City of London"]) == 0 and "City of London: 1 school, " in capsys.readouterr().out
    assert cli.main(["school", "139562"]) == 0
    out = capsys.readouterr().out
    assert "2024: 0" in out and "0 came, outside the range" in out and "no child in its reception in January 2024" in out
    assert cli.main(["school", "Hogwarts"]) == 2 and "No school" in capsys.readouterr().err


def test_the_mcp_server():
    pytest.importorskip("mcp")
    import asyncio

    from mcp.server.mcpserver.exceptions import ToolError

    from reception_places import mcp_server

    assert {t.name for t in asyncio.run(mcp_server.server.list_tools())} == {"school_reception", "council_receptions", "receptions_near"}
    with pytest.raises(ToolError, match="Kingston upon Hull"):
        mcp_server.council_receptions("Hull")
