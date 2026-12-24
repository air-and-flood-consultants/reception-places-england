# reception-places-england

**How many children will start at this primary school in the next three years, and how far can you trust the answer?**

Fewer children are starting school in England, and unevenly. Council place planners, governors and academy trusts must plan classes and budgets years ahead.
London's boroughs expect reception places needed to fall by about 2.5% between 2025/26 and 2029/30, and in inner London by 6.4% over four years, in
[London Councils' report of February 2026](https://www.londoncouncils.gov.uk/news-and-press-releases/2026/sharp-decline-london-pupil-numbers-puts-school-standards-risk).
Those are figures for whole areas. This tool gives a likely range for each of 15,715 state primary and all-through schools, for January 2027, 2028 and 2029,
and shows what the same method would have said in the past beside what happened.

- A **school place planning officer** gets a second opinion on every school in the council, and sees how wide the doubt is.
- A **governor, head teacher or trust** without a forecasting team gets a range to plan classes and money against.
- A **developer or planning consultant** arguing about a school places contribution sees the schools around a site.

[Open the demo map](https://air-and-flood-consultants.github.io/reception-places-england/) · [Method](docs/METHOD.md) · [Data and licences](DATA-LICENCES.md)

## What we found

Every forecast in the test uses only what was known three years before. We tested 62,854 of them, for the intakes of January 2023 to 2026.

- **The range is the answer, not the single number.** 82% of real intakes fell inside the range given three years before. It was built to hold 80%. The range is wide:
  about 16 children on average. For schools that take about 30 into reception, the typical range for January 2029 is 23 to 31.
- **The middle of the range was 4.9 children out.** It is the average of the school's last three intakes, moved as earlier schools like it moved. That is 5.3% better than the plain average
  (95% range 4.5% to 6.1%), and better in 133 of 153 councils and in all nine regions. It read 0.8 children too high for each school, against 2.5 for the plain average.
- **We added that middle after the test had been seen.** We first published the plain average, the best of the five simple methods we had tried. An independent check then found three simple methods
  that beat it. On January 2020 to 2022, the years we keep for choosing, two of the three tie: the middle of the range, and half last year's intake with half the average. In the test the middle was 4.9 children out
  and the other 5.1.
- **A formula in one line does about as well.** Take half of last year's intake and half of the average, and move the sum by half the change in births nearby. In the test that was 5.0 children out, 0.7% behind the middle.
  On 2020 to 2022 it was slightly ahead, 4.79 against 4.84. We publish the middle because it belongs with the range, not because it is the only good formula.
- **Machine learning was not better by enough.** Before the test we said it had to be at least 10% better than the best simple method. It was 3.5% better than the middle
  (95% range 3.1% to 3.8%), and 8.6% better than the plain average.
- **Births nearby help a little, if you use only part of the change.** Moving a school's average by the whole change in births around it overshoots: 5.3 children out, against 5.2 without births.
  Moving it by half the change gives 5.0, about 3% better than no births. The middle uses births as one of the three things it matches schools on, which made it about 1% better.
- **London is the hardest.** There the middle was 6.3 children out and 2.2 too high. The plain average was 7.1 out, and last year's intake again 6.7. The range still held 80%.
- **Areas differ.** Births near schools for January 2029 are 5% fewer across England than those behind the last three intakes. They are 7% fewer in London and 8% fewer in the South West.
  In Leeds they are 6% fewer, and in Bradford next door 1% more. This is about areas. It is not a forecast for any one school.

Typical error in children for each school, January 2023 to 2026:

| Method | Three years ahead | Too high by | One year ahead |
|---|---|---|---|
| The school's own three-year trend | 9.7 | 0.9 | 5.9 |
| Last year's intake, moved by births nearby | 5.5 | -0.9 | 4.7 |
| Average of the last three intakes, moved by births nearby | 5.3 | -0.9 | 4.4 |
| Last year's intake again | 5.3 | 2.1 | 4.6 |
| Average of the last three intakes | 5.2 | 2.5 | 4.2 |
| Half last year's intake, half the average of the last three * | 5.1 | 2.3 | 4.2 |
| Average of the last three intakes, moved by half the change in births nearby * | 5.0 | 0.8 | 4.2 |
| **Average of the last three intakes, moved as schools like it moved before (published)** * | **4.9** | **0.8** | **4.1** |
| A weighted sum of all the readings | 4.9 | 1.2 | 4.1 |
| Boosted trees (machine learning) | 4.8 | 0.5 | 3.8 |

\* Added after the test had been seen. The code for the trees is here too, for anyone who would rather have the smaller error than the simpler method.

## Use it

Not a programmer? The [demo map](https://air-and-flood-consultants.github.io/reception-places-england/) needs nothing installed. Type a school's name, council or full postcode and see its range.
If several schools match, the page lists them with their postcodes to choose from.

The rest is for whoever looks after your data. You need [Python](https://www.python.org/downloads/) 3.10 or later. Open a terminal (Terminal on a Mac, PowerShell on Windows)
and type these lines one at a time. They make a folder called `reception` and put the tool in it.

On a Mac:

```bash
python3 -m venv reception
reception/bin/python -m pip install https://github.com/air-and-flood-consultants/reception-places-england/archive/refs/heads/main.zip
reception/bin/reception-places school "SE1 1AF"
```

On Windows:

```powershell
py -m venv reception
reception\Scripts\python -m pip install https://github.com/air-and-flood-consultants/reception-places-england/archive/refs/heads/main.zip
reception\Scripts\reception-places school "SE1 1AF"
```

The examples below leave out the `reception/bin/` or `reception\Scripts\` in front.

**One school**, by name, full postcode or its official number (URN):

```bash
reception-places school "SE1 1AF"
```

Many schools share a name. Then you get a list to choose from, and `--council Southwark` makes it shorter. You need not type the whole name: "St Joseph's Primary School" also finds
St Joseph's Catholic Primary School. If one school has exactly the name you typed, you get its answer, and a line on top says how many others have all those words. It does not matter whether you write "St", "St." or "Saint", "&" or "and", or "CofE" or "Church of England".

**Every school in a council area**, in alphabetical order. It is not a ranking. Add `--csv` for a spreadsheet:

```bash
reception-places council Southwark --csv southwark.csv
```

**The schools around a site**, by latitude and longitude, or easting and northing:

```bash
reception-places near 51.4971 -0.1040 --km 1
```

Add `--json` to get every number.

### With an AI assistant

The same three questions are available to Claude, ChatGPT and other assistants that can use tools through the Model Context Protocol (MCP), the common way to plug a
program into an assistant. Install with the extra part, then add a local server that runs `reception-places-mcp` from the same folder:

```bash
reception/bin/python -m pip install "reception-places-england[mcp] @ https://github.com/air-and-flood-consultants/reception-places-england/archive/refs/heads/main.zip"
```

## What is new here

Forecasts for single schools exist. We did not find one that is open, covers all of England and shows its past errors for each school.

- The Greater London Authority makes [projections for each school](https://moderngov.harrow.gov.uk/documents/s166419/Background%20papers%20-%20Annexe%203%20-%20School%20Roll%20Projections%20Methodology%202020.pdf)
  for the London boroughs that [subscribe](https://data.london.gov.uk/dataset/gla-school-roll-projection-service-templates). They know where each school's pupils live, which open data does not.
- The Department for Education publishes [how close each council's forecast came](https://explore-education-statistics.service.gov.uk/data-catalogue/data-set/5cd4a1df-d2da-4268-8442-f66db3235f41), for whole councils.
- Some councils publish their own. [Essex](https://www.essex.gov.uk/school-organisation-and-place-planning/school-forecast-data) gives primary and secondary forecasts to 2036, with a separate paper on how accurate they have been.
- [Brighton and Hove admissions model](https://github.com/adamdennett/bh-school-model) is open, and is about who goes to which secondary school in one city.

If your council has its own forecast, it knows things this one cannot. Use this as a check on it, not in place of it. If you know of another open one, please open an issue and we will link to it.

## Limits

- **It assumes things go on as before.** It does not know about new homes, a change to the number of places, a school nearby that opens or closes, or a school whose name rises or falls.
- **It says who is likely to come.** It is not the number of places a council must provide, and on its own it is no reason to change a school. No school is called at risk.
- **About 1 in 5 falls outside the range.** The share held has slipped, from 84% for January 2023 to 80% for January 2026.
- **The range is too narrow for some.** It held 73% for schools that take fewer than 4 children, and 72% for averages from 35 to 39. In the 150 councils with 100 or more forecasts to test it held
  between 67% and 89%. In the other 3 there are too few to say. The tool gives the figures for the school's size, region or council.
- **Do not add the middles up for a council.** Each reads a little high, and that does not cancel out. Across the test they add up to 2.1% more children than came.
- **Some schools are not in the score.** 378 forecasts could not be scored. For 246 the count had no figure by then, mostly because the school had closed or merged. For 132 the count listed the school with
  no child in reception. Counted as if nobody came to any of them, the error is 5.0 and not 4.9. Another 1.1% of receptions could not be forecast, because they were too new or had a 0 in one of the three years.
- **A 0 in the count is hard to read.** It can mean a class that nobody joined, no reception class that year, or a mistake in the return. The tool shows the 0 and gives no forecast from it.
- **It withholds a forecast** for 180 of the 15,895 schools it lists. The register of 22 December 2026 has 63 of them as closed or proposed to close. Of the rest, 78 had a 0 in one of the last three Januaries,
  35 of them in January 2026, and 39 are too new.
- **Births are counted by where the mother lived at the birth.** Families move before a child is four or five. A birth year here runs from July to June and matches ten of the twelve months of a school year.
- **The counts are for January.** The children counted in January 2027 started in September 2026. That count is due out in June 2027.
- **State primary and all-through schools in England only.** Independent, special and nursery schools are not covered.

## Rebuild it

`data/` holds the small tables the tool needs. To build them again, download this repo, open a terminal in its folder and give `<folder>` as a full path outside it:

```bash
python -m pip install -e ".[build,mcp,test]"
python scripts/fetch_schools.py --raw <folder>
python scripts/fetch_births.py --raw <folder>
python scripts/read_raw.py schools --raw <folder>
python scripts/read_raw.py births --raw <folder>
python scripts/read_raw.py places --raw <folder>
python scripts/build_data.py --raw <folder>
python scripts/evaluate.py trees
python scripts/evaluate.py
python scripts/make_map.py
python -m pytest
```

## Licence

Code: Apache 2.0. Data: Open Government Licence v3.0, see [DATA-LICENCES.md](DATA-LICENCES.md). Made by [Air & Flood Consultants](https://www.airandfloodconsultants.co.uk).
