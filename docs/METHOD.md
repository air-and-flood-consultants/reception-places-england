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
- A 0 means that the count lists the school with no child in reception. It can mean a class that nobody joined, no reception class that year, or a mistake in the return. One school had 30 children in January 2023, 0 in
  2024 and 23 in 2025. We show the 0, make no forecast from three intakes that include one, and score none against one.
- The 2019 file also holds totals for councils, regions and England. We keep only the school rows.
- The files for January 2021, 2022 and 2023 on the Department's site are later corrected versions. So the school counts are as corrected, not always as first published.

**One school through time.** A school that becomes an academy gets a new number. We join numbers when they share a council and school number, or when the register names one plain successor. We
never join two that were open in the same January. That made 16,196 schools. When an infant and a junior school merge, the new school carries on from the infant school if only that one had a reception.

**Births nearby.** Live births in each small area (LSOA, usually 1,000 to 3,000 people) in each year to 30 June, from the Office for National Statistics. Each year comes from the edition that published it first, so
no later knowledge gets in. We did not use the population estimates for small areas, because the present series is built on the 2021 census, and a forecast from 2020 could not have known it.
For the forecast from January 2020 for January 2023 we need births to June 2018, published in October 2019. The tightest case in the test is the forecast from January 2022: births to June 2020 came out
on 25 February 2022. So each forecast could have been made in the June when the school count came out.

A small area counts less the further its middle is from the school. The distance at which the count fades is where the areas around the school add up to about 400 births a year, on the births of 2007 to 2012. Those were known before the
oldest forecast that anything here is fitted on. That is about 1.2 km for
the tenth of schools with the shortest distance, 2.7 km for the middle school and 10 km or more for the tenth with the longest.

Children in reception in January 2026 were born from September 2020 to August 2021. Births in the year to June 2021 cover ten of those twelve months.

## 3. The methods

| Name | What it does |
|---|---|
| Last year's intake again | the latest January |
| The school's own three-year trend | the latest January, plus the yearly change over the last two years for each year ahead |
| Average of the last three intakes | what it says |
| The two "moved by births nearby" | the figure times births for that intake, divided by births for the intakes it starts from |
| Half last year's intake, half the average of the last three | what it says |
| Average of the last three intakes, moved by half the change in births nearby | if births are down 10%, the average goes down 5% |
| Average of the last three intakes, moved as schools like it moved before | the average times the middle value of what became of earlier schools like it (section 6). This is the middle of the range, and it is published |
| A weighted sum of all the readings | nine readings with fixed weights, fitted to the smallest typical error |
| Boosted trees | 20 readings: the last five intakes, the nursery, births nearby, how schools nearby and the whole council are doing |

## 4. What was fixed before the test

We tried settings on the intakes of January 2020, 2021 and 2022 only. Then we fixed them and looked at 2023 to 2026 for the first time.

- **The rule.** The trees are published only if they beat the best simple method three years ahead by at least 10%. If not, the best simple method is.
- **Which simple method.** We had tried five. Three years ahead, the average of three and last year's intake tied on 2020 to 2022, at 4.99 each. One year ahead the average was better, 3.95 against 4.24. So the
  plain average was the choice, and it was the best of the five in the test too, at 5.21.
- **What changed after the test.** An independent check then tried about a dozen more simple methods, on the same years and the same test. It named three that beat the plain average in both, and we added those three. We now
  publish the best of them, the middle of our own range. On 2020 to 2022 it does not stand out: it and "half last year, half the average" both come to 4.84, and the second is ahead by less than 0.01. One and two
  years ahead the middle is ahead, at 3.86 against 3.91 and 4.27 against 4.30. In the test they score 4.93 and 5.10. So a choice made on 2020 to 2022 alone, from those eight, would have scored one of
  those two, and the choice we really made before the test scored 5.21.
- **A rival in one line.** A second check tried half last year's intake and half the average, moved by half the change in births nearby. Three years ahead it is 4.79 out on 2020 to 2022, better than the middle's 4.84. In the test it
  is 4.97 against 4.93: the middle is 0.7% better (95% range 0.2% to 1.1%). In London it is 6.52 against 6.33. So the middle adds little to a plain formula of the same readings. Its use is that it belongs with the range.
- **The births distance.** In the first version, the distance over which births count was set from the births of 2007 to 2024, which let a little later knowledge in. It now uses 2007 to 2012 only. No typical error
  in section 5 moved by more than 0.02.
- **The range.** Its groups, and the use of the latest two years of errors, were picked on 2020 to 2022, after we had seen the test errors of the methods in section 5, but before any range was
  tested on 2023 to 2026.

## 5. The test

62,854 forecasts three years ahead, for January 2023 to 2026. Every fit uses only outcomes known by the date of the forecast.

| Method | 1 year | 2 years | 3 years | Too high by, 3 years | Within 5 children, 3 years |
|---|---|---|---|---|---|
| The school's own three-year trend | 5.95 | 7.74 | 9.66 | 0.91 | 45% |
| Last year's intake, moved by births nearby | 4.73 | 5.03 | 5.46 | -0.85 | 59% |
| Average of the last three intakes, moved by births nearby | 4.44 | 4.89 | 5.34 | -0.86 | 60% |
| Last year's intake again | 4.56 | 4.87 | 5.30 | 2.06 | 66% |
| Average of the last three intakes | 4.24 | 4.71 | 5.21 | 2.50 | 65% |
| Half last year's intake, half the average of the last three | 4.21 | 4.61 | 5.10 | 2.28 | 65% |
| Average of the last three intakes, moved by half the change in births nearby | 4.21 | 4.62 | 5.05 | 0.82 | 65% |
| Average of the last three intakes, moved as schools like it moved before | 4.12 | 4.52 | 4.93 | 0.77 | 66% |
| A weighted sum of all the readings | 4.11 | 4.49 | 4.92 | 1.16 | 66% |
| Boosted trees | 3.77 | 4.35 | 4.76 | 0.49 | 66% |

"The middle" below is the published method, the last but two in the table. The ranges in brackets come from drawing the councils again 4,000 times.

- **The middle gains 5.3% on the average of three** (95% range 4.5% to 6.1%). It is better in 133 of 153 councils and in every region.
- **The trees gain 3.5% on the middle** (95% range 3.1% to 3.8%), and 8.6% on the average of three (7.7% to 9.5%). Both are short of 10%. One year ahead they gain 8.6% on the middle.
- **A longer formula adds nothing.** The weighted sum, with more readings, gains 0.3% on the middle, and its 95% range, -0.1% to 0.7%, includes none.
- **The trees' gain is steady.** With councils left out of the fit it is 3.5%. With fewer leaves, more leaves, half the rounds, or starting a year later, it is between 3.3% and 3.6%.
- **Births.** Moving the average by the whole change in births makes it worse, 5.34 against 5.21. Moving it by half the change makes it 3.1% better (95% range 2.4% to 3.8%), in 117 of 153 councils.
- **The average of three is better than last year's intake** in 95 of 153 councils. The middle is 6.9% better than last year's intake (95% range 6.1% to 7.6%).

By the year forecast, three years ahead:

| January | The middle | Too high by | Average of three | Last year's intake | Trees |
|---|---|---|---|---|---|
| 2023 | 4.66 | 0.67 | 4.89 | 4.92 | 4.46 |
| 2024 | 4.83 | 0.45 | 4.98 | 5.17 | 4.70 |
| 2025 | 5.03 | 0.85 | 5.35 | 5.46 | 4.87 |
| 2026 | 5.23 | 1.13 | 5.61 | 5.64 | 5.02 |

By region, three years ahead:

| Region | The middle | Too high by | Average of three | Last year's intake | Trees | Inside the range |
|---|---|---|---|---|---|---|
| East Midlands | 4.84 | 0.71 | 5.09 | 5.30 | 4.68 | 82% |
| East of England | 4.92 | 0.40 | 5.16 | 5.18 | 4.76 | 82% |
| London | 6.33 | 2.18 | 7.05 | 6.69 | 6.09 | 80% |
| North East | 4.83 | 0.59 | 5.04 | 5.34 | 4.65 | 81% |
| North West | 4.30 | 0.62 | 4.47 | 4.73 | 4.16 | 84% |
| South East | 5.20 | 0.42 | 5.37 | 5.35 | 5.02 | 82% |
| South West | 4.78 | 1.00 | 5.13 | 5.22 | 4.60 | 81% |
| West Midlands | 4.66 | 0.46 | 4.76 | 4.97 | 4.51 | 83% |
| Yorkshire and the Humber | 4.65 | 0.67 | 4.95 | 5.14 | 4.48 | 83% |

**Left out of the score.** 378 forecasts could not be scored. For 246 the count had no figure for the school by then. For 132 it listed the school with no child in reception. If each of the 378 counts as nobody came, the
typical error of the middle is 4.99 and not 4.93. Another 668 receptions, 1.1%, could not be forecast: 484 were too new, and 184 had a 0 in one of the three years a forecast starts from.

**Adding up.** All the middles in the test add up to 2.1% more children than came. So they should not be added up for a council.

## 6. The range and its middle

We put each school with earlier ones like it:

- **size**: average of the last three intakes under 12, 12, 20, 28, 40, 55 or 70 and up;
- **last intake**: more than 7% below that average, more than 7% above it, or between;
- **births nearby**, for the year forecast against those for the last three intakes: more than 8% fewer, up to 8% fewer, or more.

Then we look at what became of them, as a share of their average, in the latest two years known. The range runs from the 10% point to the 90% point, and the middle is the 50% point. Where fewer than 50 earlier cases match, births are left out, and then the
last intake.

| January, three years ahead | Inside | Fewer came | More came | Width |
|---|---|---|---|---|
| 2023 | 84% | 8% | 9% | 15.6 |
| 2024 | 82% | 8% | 10% | 15.7 |
| 2025 | 82% | 9% | 9% | 15.7 |
| 2026 | 80% | 10% | 10% | 15.5 |

One year ahead 82% fell inside, with a width of 13.0. With whole councils left out of the earlier cases, three years ahead, it is still 82%.

**What each part adds.** The score below is lower for a range that is narrow and right. "Out by" is the typical error of its middle.

| Range built on | Inside | Width | Score | Out by |
|---|---|---|---|---|
| Size only | 81% | 15.4 | 1.228 | 5.11 |
| Size and last intake | 81% | 15.2 | 1.193 | 4.98 |
| Size, last intake and births nearby (published) | 82% | 15.6 | 1.178 | 4.93 |

One number for all schools, the middle value of every recent case, gives 5.13. With the latest year of errors only, the middle is 4.94 out, and with the latest three years 4.93. With whole councils left out it is 4.94.

**Where it does badly.** The share held by average intake, three years ahead:

| Average intake | Forecasts | Inside | Fewer came | More came |
|---|---|---|---|---|
| under 4 | 319 | 73% | 6% | 21% |
| 4 to 5 | 704 | 78% | 9% | 14% |
| 20 to 23 | 3,369 | 75% | 9% | 16% |
| 28 to 30 | 10,498 | 87% | 8% | 5% |
| 31 to 34 | 1,581 | 74% | 12% | 15% |
| 35 to 39 | 2,309 | 72% | 12% | 16% |

Schools that fill one class of 30 are among the easiest. Those a little above one class are the hardest. We saw this after the test and did not change the groups. The tool gives each school the figure for its own size.

## 7. What the births say for England

Births behind the intake of January 2027 are 1.8% more than those behind January 2026. For January 2028 they are 1.8% fewer, and for January 2029 2.0% fewer. The schools counted here had 568,310 children in reception in
January 2026, 14% fewer than in January 2017, the highest year since 2012.

**Near schools.** The page and the README also compare births near each school for January 2029 with those behind its last three intakes, January 2024 to 2026. Each school counts by its average intake. That is a different
comparison from the one above, against three years and not one, and it gives 5.1% fewer for England. By region it runs from 8.4% fewer in the South West to 1.9% fewer in the West Midlands. 84% of schools have fewer
births nearby than before.
