"""Download the Department for Education's yearly school files (January 2012 to 2026, the years with a count by year group) and the schools register.

    python scripts/fetch_schools.py --raw <folder>

Files land in <folder>/spc and <folder>/gias. A file that is already there is kept.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import requests

MEDIA = "https://assets.publishing.service.gov.uk/media/"
ZIPS = {
    2012: "5a7a100ee5274a319e777952/sfr10-2012ud.zip",
    2013: "5a7c1750e5274a1f5cc75bb1/SFR21-2013_UD.zip",
    2014: "5a80260de5274a2e8ab4e77a/SFR15_2014_Underlying_data_v102.zip",
    2015: "5a7f22f6ed915d74e62289c9/SFR16_2015_Underlying_Data.zip",
    2016: "5a7f3f4ced915d74e62294a7/SFR20_2016_Underlying_Data.zip",
    2017: "5a824241ed915d74e340292a/SFR28_2017_Underlying_Data.zip",
    2018: "5bb73f48ed915d23980938e9/schools_pupils_and_their_characteristics_2018_underlying_data.zip",
    2019: "5d5bcd81ed915d08d612d802/Schools_Pupils_and_their_Characteristics_2019_Underlying_Data.zip",
}
EES = "https://content.explore-education-statistics.service.gov.uk/api/releases/"
CSVS = {
    2020: "759ddb6d-b508-4f92-8c64-c517c473d75f/files/80679465-6526-4cf3-988b-08d8450ea5ed",
    2021: "18afd52c-ef75-406c-993e-e6459781dbcc/files/fdaddf18-6fe3-4e98-f98d-08d9f07b0e70",
    2022: "b71871a9-3207-4e83-8c5f-15eefdd2f458/files/e8e3b219-fc2b-4879-b865-08db084499bf",
    2023: "5597d8c4-ae2c-43cd-ba21-c6cbe80c5e4a/files/b8c76abf-5e7d-4aaa-86f1-b51ed83844a9",
    2024: "2f8715b4-4707-45a3-82e3-c3a1a4366f06/files/6cd4ed6e-1277-4231-8bbd-d4efdf47c3c6",
    2025: "63491b17-2037-4533-b719-d3656aaf6ed5/files/3dc88c32-da52-4aff-b6d0-0126de016844",
    2026: "3169400e-e208-4e6c-be15-77f49efcb9c0/files/3d6359e3-0733-4a4c-a829-66aec003966d",
}
REGISTER_DATE = "20261222"
REGISTER = f"https://ea-edubase-api-prod.azurewebsites.net/edubase/downloads/public/edubasealldata{REGISTER_DATE}.csv"
LINKS = f"https://ea-edubase-api-prod.azurewebsites.net/edubase/downloads/public/links_edubasealldata{REGISTER_DATE}.csv"


def get(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 1000:
        print("have", path.name, flush=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    with requests.get(url, stream=True, timeout=180) as r:
        r.raise_for_status()
        with open(part, "wb") as f:
            for block in r.iter_content(1 << 20):
                f.write(block)
    part.replace(path)
    print(f"got {path.name} {path.stat().st_size / 1e6:.1f} MB", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", required=True, type=Path)
    raw = ap.parse_args().raw
    for y, u in ZIPS.items():
        get(MEDIA + u, raw / "spc" / f"{y}.zip")
    for y, u in CSVS.items():
        get(EES + u, raw / "spc" / f"{y}.csv")
    get(REGISTER, raw / "gias" / "register.csv")
    get(LINKS, raw / "gias" / "links.csv")


if __name__ == "__main__":
    main()
