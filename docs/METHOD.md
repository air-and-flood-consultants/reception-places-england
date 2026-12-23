# Method

All errors are in children for each school. "Typical error" is the average size of the miss. "Too high by" is the average of forecast minus real intake.

## 1. The question and the clock

The Department for Education counts pupils each January and publishes the count of every school in June. The latest is January 2026. We forecast the number in reception in January 2027,
2028 and 2029, for the children who start in September 2026, 2027 and 2028.

A forecast "from January 2020" is dated 31 December 2020. It may use school counts up to January 2020, and births that were published by that day. So "three years ahead" is from the count
of January 2020 to the count of January 2023.

## 2. The data

**Intakes.** Children in reception, full time and part time, at each mainstream state school from January 2012 to January 2026.

- Until January 2014 a count of 1 or 2 is hidden. We use 1.5 for each hidden cell.
- The 2019 file also holds totals for councils, regions and England. We keep only the school rows.
- The files for January 2021, 2022 and 2023 on the Department's site are later corrected versions. So the school counts are as corrected, not always as first published.

**One school through time.** A school that becomes an academy gets a new number. We join numbers when they share a council and school number, or when the register names one plain successor. We
never join two that were open in the same January. That made 16,196 schools. When an infant and a junior school merge, the new school carries on from the infant school if only that one had a reception.

**Births nearby.** Live births in each small area (LSOA, usually 1,000 to 3,000 people) in each year to 30 June, from the Office for National Statistics. Each year comes from the edition that published it first, so
no later knowledge gets in. We did not use the population estimates for small areas, because the present series is built on the 2021 census, and a forecast from 2020 could not have known it.
For the forecast from January 2020 for January 2023 we need births to June 2018, published in October 2019. The tightest case in the test is the forecast from January 2022: births to June 2020 came out
on 25 February 2022. So each forecast could have been made in the June when the school count came out.

A small area counts less the further its middle is from the school. The distance at which the count fades is where the areas around the school add up to about 400 births a year. That is about 1.2 km for
the tenth of schools with the shortest distance, 2.8 km for the middle school and 10 km or more for the tenth with the longest.

Children in reception in January 2026 were born from September 2020 to August 2021. Births in the year to June 2021 cover ten of those twelve months.

## 3. The methods

| Name | What it does |
|---|---|
| Last year's intake again | the latest January |
| The school's own three-year trend | the latest January, plus the yearly change over the last two years for each year ahead |
| Average of the last three intakes | what it says |
| The two "moved by births nearby" | the figure times births for that intake, divided by births for the intakes it starts from |
| A weighted sum of all the readings | nine readings with fixed weights, fitted to the smallest typical error |
| Boosted trees | 20 readings: the last five intakes, the nursery, births nearby, how schools nearby and the whole council are doing |

## 4. What was fixed before the test

We tried settings on the intakes of January 2020, 2021 and 2022 only. Then we fixed them and looked at 2023 to 2026 for the first time.

- **The rule.** The trees are published only if they beat the best simple method three years ahead by at least 10%. If not, the best simple method is.
- **Which simple method.** Three years ahead, the average of three and last year's intake tied on 2020 to 2022, at 4.99 each. One year ahead the average was better, 3.95 against 4.24. So the average was the
  choice. It was also the best simple method in the test, so choosing it before or after gives the same answer.
- **The range.** Its groups, and the use of the latest two years of errors, were picked on 2020 to 2022, after we had seen the test errors of the methods in section 5, but before any range was
  tested on 2023 to 2026.

## 5. The test

62,854 forecasts three years ahead, for January 2023 to 2026. Every fit uses only outcomes known by the date of the forecast.

| Method | 1 year | 2 years | 3 years | Too high by, 3 years | Within 5 children, 3 years |
|---|---|---|---|---|---|
| The school's own three-year trend | 5.95 | 7.74 | 9.66 | 0.91 | 45% |
| Last year's intake, moved by births nearby | 4.72 | 5.03 | 5.46 | -0.83 | 59% |
| Average of the last three intakes, moved by births nearby | 4.44 | 4.89 | 5.33 | -0.83 | 60% |
| Last year's intake again | 4.56 | 4.87 | 5.30 | 2.06 | 66% |
| Average of the last three intakes | 4.24 | 4.71 | 5.21 | 2.50 | 65% |
| A weighted sum of all the readings | 4.11 | 4.50 | 4.92 | 1.16 | 66% |
| Boosted trees | 3.77 | 4.35 | 4.76 | 0.49 | 66% |

- **The trees gain 8.6% on the average of three** (95% range 7.7% to 9.6%, from drawing the councils again 4,000 times). That is short of 10%. One year ahead they gain 11.1%, but the rule was set for three.
- **Most of that is not the trees.** The weighted sum, a plain formula with fewer of the readings, gains 5.5%. The trees gain 3.3% on it.
- **The gain is steady.** With councils left out of the fit it is 8.6%. With fewer leaves, more leaves, half the rounds, or starting a year later, it is between 8.4% and 8.7%.
- **The average of three is only 1.7% better than last year's intake** (95% range 0.7% to 2.7%), and better in 95 of 153 councils.

By the year forecast, three years ahead:

| January | Average of three | Too high by | Last year's intake | Trees |
|---|---|---|---|---|
| 2023 | 4.89 | 1.96 | 4.92 | 4.46 |
| 2024 | 4.98 | 2.15 | 5.17 | 4.69 |
| 2025 | 5.35 | 2.82 | 5.46 | 4.88 |
| 2026 | 5.61 | 3.06 | 5.64 | 5.01 |

By region, three years ahead:

| Region | Average of three | Too high by | Last year's intake | Trees | Inside the range |
|---|---|---|---|---|---|
| East Midlands | 5.09 | 2.44 | 5.30 | 4.68 | 82% |
| East of England | 5.16 | 1.95 | 5.18 | 4.76 | 82% |
| London | 7.05 | 4.72 | 6.69 | 6.08 | 80% |
| North East | 5.04 | 2.27 | 5.34 | 4.65 | 81% |
| North West | 4.47 | 2.03 | 4.73 | 4.16 | 84% |
| South East | 5.37 | 2.22 | 5.35 | 5.01 | 82% |
| South West | 5.13 | 2.59 | 5.22 | 4.61 | 81% |
| West Midlands | 4.76 | 1.99 | 4.97 | 4.50 | 83% |
| Yorkshire and the Humber | 4.95 | 2.46 | 5.14 | 4.47 | 83% |

**Left out of the score.** 378 forecasts were for schools with no reception by then. If each counts as nobody came, the typical error of the average is 5.27 and not 5.21. Another 668 receptions, 1.1%, had too short
a history to forecast.

## 6. The range

We put each school with earlier ones like it:

- **size**: average of the last three intakes under 12, 12, 20, 28, 40, 55 or 70 and up;
- **last intake**: more than 7% below that average, more than 7% above it, or between;
- **births nearby**, for the year forecast against those for the last three intakes: more than 8% fewer, up to 8% fewer, or more.

Then we look at what became of them, as a share of their average, in the latest two years known. The range runs from the 10% point to the 90% point. Where fewer than 50 earlier cases match, births are left out, and then the
last intake.

| January, three years ahead | Inside | Fewer came | More came | Width |
|---|---|---|---|---|
| 2023 | 84% | 8% | 9% | 15.5 |
| 2024 | 83% | 8% | 10% | 15.7 |
| 2025 | 82% | 9% | 9% | 15.7 |
| 2026 | 80% | 10% | 9% | 15.5 |

One year ahead 82% fell inside, with a width of 13.0. With whole councils left out of the earlier cases, three years ahead, it is still 82%.

**What each part adds.** The score below is lower for a range that is narrow and right.

| Range built on | Inside | Width | Score |
|---|---|---|---|
| Size only | 81% | 15.4 | 1.228 |
| Size and last intake | 81% | 15.2 | 1.193 |
| Size, last intake and births nearby (published) | 82% | 15.6 | 1.178 |

**Where it does badly.** The share held by average intake, three years ahead:

| Average intake | Forecasts | Inside | Fewer came | More came |
|---|---|---|---|---|
| under 4 | 319 | 73% | 6% | 21% |
| 4 to 5 | 704 | 78% | 9% | 13% |
| 20 to 23 | 3,369 | 75% | 9% | 16% |
| 28 to 30 | 10,498 | 87% | 8% | 5% |
| 31 to 34 | 1,581 | 74% | 12% | 15% |
| 35 to 39 | 2,309 | 72% | 12% | 16% |

Schools that fill one class of 30 are among the easiest. Those a little above one class are the hardest. We saw this after the test and did not change the groups. The tool gives each school the figure for its own size.

## 7. What the births say for England

Births behind the intake of January 2027 are 1.8% more than those behind January 2026. For January 2028 they are 1.8% fewer, and for January 2029 2.0% fewer. The schools counted here had 568,310 children in reception in
January 2026, 14% fewer than in January 2017, the highest year since 2012.

**Near schools.** The page and the README also compare births near each school for January 2029 with those behind its last three intakes, January 2024 to 2026. Each school counts by its average intake. That is a different
comparison from the one above, against three years and not one, and it gives 5.0% fewer for England. By region it runs from 8.3% fewer in the South West to 1.9% fewer in the West Midlands. 84% of schools have fewer
births nearby than before.
