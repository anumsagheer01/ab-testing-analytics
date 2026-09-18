# Experiment Analytics

Two real, already-randomized product experiments, check the
randomization, run the primary test, check
whether checking it early would have changed the call, and write the
decision down.

## What this is

Two datasets, both already
randomized experiments with real logged outcomes:

1. **An ecommerce landing page test.** 294,478 real visits to a live
   ecommerce site over 22 days, randomly split between an existing page
   and a redesigned one. Outcome: did the visitor convert.
2. **The Cookie Cats gate placement test.** 90,189 real installs of a
   mobile puzzle game, randomly split between a progression gate at
   level 30 and one at level 40. Outcome: did the player come back 1 day
   and 7 days later.

Both tests were genuinely randomized when they ran, which matters,
because it means the causal claims in this project are on real footing.

## The four things this project actually does

**1. Checks the randomization before trusting the result.**
Every result below is preceded by a sample ratio mismatch (SRM) check. The ecommerce
test passes this check. The Cookie Cats test does not; its 44,700 /
45,489 split is off 50/50 by more than chance would explain (p = 0.0086).
That gets reported, not buried, in `docs/memo_cookie_cats_results.md`.

**2. Runs the actual test, properly.**
Two-proportion z-tests with Wilson confidence intervals on both primary
metrics, a bootstrap confidence interval as a second, distribution-free
check on the Cookie Cats retention result, and a by-country and
by-engagement-level breakdown to check whether each result holds up
everywhere or is really a story about one segment.

![Conversion result](outputs/charts/ecommerce_conversion_result.png)

The redesigned ecommerce page does not beat the existing page. Control
converts at 12.04%, treatment at 11.88%, p = 0.190. That direction holds
in two of the three countries checked individually, so it is not one
region's noise getting hidden by another's.

![Retention result](outputs/charts/cookie_cats_retention.png)

Cookie Cats tells a different story. Day 1 retention is not significant
(p = 0.074), but day 7 retention clearly is (p = 0.0016), and it favors
keeping the gate at level 30. That gap is not evenly spread across
players either.

![Retention by engagement](outputs/charts/retention_by_engagement.png)

The least-engaged quartile of players shows almost no gap. The
most-engaged quartile, the players a game most wants to keep, shows a
2.5 point gap in favor of the earlier gate. A change that looked neutral
on average would have been a real loss concentrated exactly where it
hurts most.

**3. Checks whether watching the test daily would have changed anything.**
The ecommerce test has real timestamps, so it is possible to ask: if someone
had checked the p-value every day and stopped the moment it looked
significant, would they have shipped the wrong thing.

![Sequential monitoring](outputs/charts/sequential_monitoring.png)

In this specific run, no. The cumulative p-value never crossed 0.05 at
any point across the 23 days the test ran. 

**4. Writes the decision down.**
Three memos live in `docs/`: a pre-test design memo laying out the
hypothesis, minimum detectable effect, sample size, and stopping rule
before results are read, and two results memos, one per test, each
ending in an explicit recommendation. 




## How to run it

```bash
pip install -r requirements.txt
python run_analysis.py
```

That cleans both datasets, runs every statistical test, regenerates
every chart, rewrites `outputs/summary_report.md`, and rebuilds
`dashboard/index.html` with the fresh numbers. 

## Project layout

```
experiment-analytics/
├── data/                              real source CSVs, see docs/data_dictionary.md
├── src/
│   ├── data_prep.py                   loads and cleans both datasets
│   ├── srm_check.py                   sample ratio mismatch checker
│   ├── conversion_test.py             ecommerce test: z-test, CI, by-country
│   ├── sequential_monitoring.py       day-by-day cumulative significance
│   ├── retention_test.py              Cookie Cats: z-test, bootstrap CI, by engagement
│   ├── power_calculator.py            sample size and power calculator
│   └── visualize.py                   chart generation
├── docs/
│   ├── data_dictionary.md             column definitions, sources, known data issues
│   ├── memo_ecommerce_test_design.md  pre-test design memo
│   ├── memo_ecommerce_test_results.md results memo and recommendation
│   └── memo_cookie_cats_results.md    results memo and recommendation
├── dashboard/
│   ├── template.html                  dashboard source (data injected at build time)
│   ├── index.html                     generated, ready to open directly
│   ├── data.json                      generated, same numbers in raw form
│        
├── outputs/
│   ├── charts/                        generated PNGs
│   └── summary_report.md              generated findings, numbers included
└── run_analysis.py                    runs everything end to end
``
