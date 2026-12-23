"""Download births by small area (LSOA) for each year to 30 June, each from the edition that published that year first.

    python scripts/fetch_births.py --raw <folder>

Files land in <folder>/births. A file that is already there is kept. The Office for National Statistics publishes these as "user requested
data". Every edition stays on its site, which is what makes a fair test possible: a forecast made in the past can use the file of the time.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fetch_schools import get

SITE = "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/"
EDITIONS = {
    # file: (address, the years to June it is used for, the day it was published)
    "2018.zip": ("10773birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyear2001to2018/birthsbylsoamidyear01to18.zip", "2007 to 2018", "2019-10-24"),
    "2019.xlsx": ("12627birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyear2001to2019/birthsbylsoamidyear01to19.xlsx", "2019", "2020-12-11"),
    "2020.zip": ("14318birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyearperiods1julyto30june2011to2020/publishedbirthsbylsoamidyear20112020.zip", "2020", "2022-02-25"),
    "2021.xlsx": ("15357birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyearperiods1julyto30june2000to2021/birthsbylsoamidyear01to21.xlsx", "2021", "2022-12-19"),
    "2022.xlsx": ("2006birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2021to2022/birthsbylsoamidyear22.xlsx", "2022", "2024-04-30"),
    "2023.xlsx": ("2454birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2022to2023/birthsbylsoamidyear23.xlsx", "2023", "2024-11-01"),
    "2024.xlsx": ("3095birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2023to2024/birthsbylsoamidyear24.xlsx", "2024", "2025-10-30"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", required=True, type=Path)
    raw = ap.parse_args().raw
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda f: get(SITE + EDITIONS[f][0], raw / "births" / f), EDITIONS))


if __name__ == "__main__":
    main()
