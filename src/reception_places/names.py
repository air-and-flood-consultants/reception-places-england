"""Two ways of writing one name become the same: "St. Mary's C.E." and "Saint Marys Church of England", "Kensington & Chelsea" and "Kensington and Chelsea".

The page uses the same rules: ``scripts/make_map.py`` writes the lists below into it. So keep them to patterns that mean the same in Python and in JavaScript.
"""

from __future__ import annotations

import re
import unicodedata

NAME = [
    ("['`\u2018\u2019\u02bc\u2032]", ""),
    ("&", " and "),
    (r"\.(?=[a-z]\b)", ""),  # initials: "L.E.A.D." is "LEAD"
    ("[^a-z0-9]+", " "),  # full stops, commas, hyphens, brackets
    (r"\bsaint\b", "st"),
    (r"\b(c of e|c ofe|cofe|c e|ce|coe)\b", "church of england"),
    (r"\b(roman catholic|r c|rc)\b", "catholic"),
]
COUNCIL = [
    (r"\b(the )?(london|royal|metropolitan) borough of\b", " "),
    (r"\b((city|county|borough|metropolitan|district|unitary) )*council\b", " "),
]
ONLY_COUNCIL = [("^ *of the ", ""), (r"\bcorporation\b", " "), (r"\b(city|county) of\b(?! london)", " "), (r"\bcounty\b", " ")]


def _apply(v: str, rules) -> str:
    for a, b in rules:
        v = re.sub(a, b, v)
    return " ".join(v.split())


def level(v) -> str:
    """The name in small letters without accents, stops, commas or apostrophes, with "&" as "and" and the usual short forms written out."""
    v = "".join(c for c in unicodedata.normalize("NFKD", str(v).lower()) if not unicodedata.combining(c))
    return _apply(v, NAME)


def level_query(v) -> str:
    """What was typed to find a school, which may have a council in it: the same as ``level``, without "Council" and "London Borough of"."""
    return _apply(level(v), COUNCIL)


def level_council(v) -> str:
    """The same for a council, without "Council", "London Borough of", "City of" and the like. "City of London" stays whole, because London is not one council."""
    return _apply(level(v), COUNCIL + ONLY_COUNCIL)
