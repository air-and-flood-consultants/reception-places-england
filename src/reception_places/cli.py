"""Command line: reception-places school | council | near"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .tool import AHEAD, NotFound, council, near, school, sheet


def _between(v):
    return f"{v[0]} to {v[1]}"


def _n(n, one="school", many="schools"):
    return f"{n:,} {one if n == 1 else many}"


def _school(r):
    print(f"{r['school']}, {r['council']}, {r['postcode'] or 'no postcode'} (URN {r['urn']})")
    if r["forecast"]:
        print("Children likely to be in reception (8 in 10 earlier schools like this one were in the range):")
        for y, f in r["forecast"].items():
            print(f"  January {y}, started {f['started']}: {_between(f['likely_range'])}, middle {f['middle']}")
        g = r["how_good_three_years_ahead"]
        print(f"The average of its last three intakes is {r['average_of_last_three']}. How the middle did three years ahead, for January 2023 to 2026:")
        print(f"  Schools with an average intake of {g['schools_with_an_average_intake_of']}: {g['the_middle_was_out_by']:.1f} children out, and "
              f"{abs(g['and_read_too_high_by']):.1f} too {'high' if g['and_read_too_high_by'] >= 0 else 'low'} on average. {g['real_intakes_inside_the_range']:.0%} fell inside the range.")
        g = r["how_good_in_this_region"]
        print(f"  Schools in {g['region']}: {g['the_middle_was_out_by']:.1f} out, against {g['last_intake_again_was_out_by']:.1f} for last year's intake again. "
              f"{g['real_intakes_inside_the_range']:.0%} fell inside the range.")
        b = r["forecast"][AHEAD[-1]]
        print(f"Behind the {AHEAD[-1]} range: {b['earlier_schools_behind_it']:,} earlier forecasts, matched on {b['matched_on']}. Births nearby for that year are "
              f"{b['births_nearby_against_last_three_intakes']:+.0%} against those behind the last three intakes.")
    else:
        print(r["why_no_forecast"])
    print("In reception each January: " + ", ".join(f"{y}: {v}" for y, v in r["reception_in_january"].items()) + ".")
    if r["past_forecasts_three_years_ahead"]:
        print("What this method would have said three years before:")
        for p in r["past_forecasts_three_years_ahead"]:
            print(f"  January {p['january']}: {_between(p['range_then'])}. {p['came']} came{'' if p['inside'] else ', outside the range'}.")


def _others(r):
    n = r.get("other_schools_with_all_these_words")
    if n:
        print(f"{_n(n, 'other school has', 'other schools have')} all these words in a longer name, such as one with \"Catholic\" or \"CofE\" in it. "
              "If you meant one of those, type more of its name, its postcode or its number (URN).")


def _table(rows, extra=None):
    print(f"  {'School':<46}{'Jan 2026':>9}" + "".join(f"{f'Jan {y}':>12}" for y in AHEAD) + (f"{'km':>6}" if extra else ""))
    for r in rows:
        cells = "".join(f"{_between(r['forecast'][y]['likely_range']):>12}" for y in AHEAD) if r["forecast"] else f"{'no forecast':>36}"
        print(f"  {r['school'][:45]:<46}{r['reception_in_january'].get(2026, '-'):>9}{cells}" + (f"{r[extra]:>6}" if extra else ""))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="reception-places", description="How many children are likely to start at each state primary school in England, three years ahead.")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--json", action="store_true", help="print the full answer as JSON")
    either = argparse.ArgumentParser(add_help=False)
    either.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("school", help="one school, by name, full postcode or URN", parents=[either])
    s.add_argument("query")
    s.add_argument("--council")
    c = sub.add_parser("council", help="every school in a council area, in alphabetical order", parents=[either])
    c.add_argument("name")
    c.add_argument("--csv", metavar="FILE", help="write a spreadsheet file instead")
    p = sub.add_parser("near", help="schools around a spot: latitude longitude, or easting northing", parents=[either])
    p.add_argument("x", type=float)
    p.add_argument("y", type=float)
    p.add_argument("--km", type=float, default=2.0)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "council" and a.csv:
            d = sheet(a.name)
            try:
                d.to_csv(a.csv, index=False, encoding="utf-8-sig")
            except OSError as e:
                print(f"Could not write {a.csv}: {e.strerror or e}", file=sys.stderr)
                return 1
            print(f"{_n(len(d))} written to {a.csv}")
            return 0
        r = school(a.query, a.council) if a.cmd == "school" else council(a.name) if a.cmd == "council" else near(a.x, a.y, a.km)
    except NotFound as e:
        print(e, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    if "choose_one" in r:
        print(f"{r['matches']:,} schools match. Use the number (URN){'' if a.council else ' or add --council'}:")
        for m in r["choose_one"]:
            print(f"  {m['urn']}  {m['school']}, {m['council']}, {m['postcode']}")
        if r["matches"] > len(r["choose_one"]):
            print(f"  and {r['matches'] - len(r['choose_one'])} more")
        _others(r)
        return 0
    if a.cmd == "school":
        _others(r)  # first, because the answer may be for another school than the one meant
        _school(r)
    elif a.cmd == "council":
        k = r["children_in_reception"]
        print(f"{r['council']}: {_n(r['schools'])}, {r['with_a_forecast']} with a forecast. In alphabetical order, not a ranking.")
        if r["with_no_child_in_reception_in_2026"]:
            print(f"The count of January 2026 shows no child in reception at {r['with_no_child_in_reception_in_2026']} of them.")
        print("Children in reception, all of them: " + ", ".join(f"{v:,.0f} in January {y}" for y, v in k.items()) + ".")
        t = r["past_forecasts_here_three_years_ahead"]
        if t["tested"]:
            print(f"Tested here: of {_n(t['tested'], 'forecast', 'forecasts')} made three years before January 2023 to 2026, {t['real_intakes_inside_the_range']:.0%} held."
                  + (f" {_n(t['not_scored_because_the_count_was_0'], 'more is', 'more are')} not scored, because the count then showed no child in reception." if t["not_scored_because_the_count_was_0"] else ""))
        _table(r["in_alphabetical_order"])
    else:
        print(f"{_n(r['schools'])} with a reception in the latest counts within {r['within_km']:g} km in a straight line" + (", the nearest 30:" if r["schools"] > 30 else ":"))
        _table(r["nearest_first"], "km_away")
    print(r["note"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
