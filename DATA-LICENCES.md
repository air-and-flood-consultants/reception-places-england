# Data, licences and attribution

The code is Apache 2.0. The tables in `data/` are derived from the open data below and are published under the same terms as their sources, which
allow commercial use with attribution. None needs an account or a key.

| Data | Publisher | Licence | Used for |
|---|---|---|---|
| [Schools, pupils and their characteristics](https://www.gov.uk/government/collections/statistics-school-and-pupil-numbers), school level files, January 2012 to January 2026 | Department for Education | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | children in reception at each school |
| [Get Information about Schools](https://get-information-schools.service.gov.uk/), register and links between schools, 22 December 2026 | Department for Education | Open Government Licence v3.0 | names, positions, open or closed, and which school follows which. No names of staff are kept |
| [Births by small area (LSOA), years to 30 June](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datalist?filter=user_requested_data), seven editions, listed below | Office for National Statistics | [Open Government Licence v3.0](https://www.ons.gov.uk/help/termsandconditions) | births near each school |
| [Small area positions (LSOA, December 2021) and the lookup from 2011 to 2021](https://geoportal.statistics.gov.uk/) | Office for National Statistics | Open Government Licence v3.0 | where the births are |
| [Country outlines](https://geoportal.statistics.gov.uk/), December 2025 | Office for National Statistics | Open Government Licence v3.0 | keeping answers to England |

Attribution to keep if you reuse the tables:

> Contains Department for Education data licensed under the Open Government Licence v3.0. Source: Office for National Statistics licensed under the
> Open Government Licence v3.0. Contains OS data © Crown copyright and database right 2026.

The demo page draws its background from OpenStreetMap tiles, © OpenStreetMap contributors. No OpenStreetMap data is in the tables or the results.

## Which births file is used for which year

Each year is taken from the edition that published it first. That is what makes a fair test possible.

| Year to 30 June | ONS reference | Published |
|---|---|---|
| 2007 to 2018 | [10773](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/10773birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyear2001to2018) | 24 October 2019 |
| 2019 | [12627](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/12627birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyear2001to2019) | 11 December 2020 |
| 2020 | [14318](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/14318birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyearperiods1julyto30june2011to2020) | 25 February 2022 |
| 2021 | [15357](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/15357birthsbylowerlayersuperoutputarealsoaenglandandwalesmidyearperiods1julyto30june2000to2021) | 19 December 2022 |
| 2022 | [2006](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/2006birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2021to2022) | 30 April 2024 |
| 2023 | [2454](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/2454birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2022to2023) | 1 November 2024 |
| 2024 | [3095](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/adhocs/3095birthsbylowerlayersuperoutputarealsoainenglandandwalesmidyear2023to2024) | 30 October 2025, corrected 3 December 2025 (the table for girls, which we do not use) |

## Where the build looks for the downloads

```
spc/2012.zip to 2019.zip, 2020.csv to 2026.csv     written by scripts/fetch_schools.py
gias/register.csv, gias/links.csv                  written by scripts/fetch_schools.py
births/2018.zip and six more                       written by scripts/fetch_births.py
work/                                              written by scripts/read_raw.py
ons/countries.geojson                              fetched by scripts/build_data.py the first time it runs
```

The register is offered by day. If the address in `scripts/fetch_schools.py` no longer answers, change `REGISTER_DATE` to a recent day. A few names,
positions and links will then differ.

The school files for January 2021, 2022 and 2023 on the Department's site are later corrected versions (their names end in 220216, 20230302 and
23112023). So the school counts are as corrected, not always as first published.
