# Experiment Analytics

Two real, already-randomized product experiments, analyzed the way a
growth or product data scientist actually has to: check the
randomization before trusting anything, run the primary test, check
whether checking it early would have changed the call, and write the
decision down somewhere a stakeholder can read it without opening a
notebook.

## What this is

Nothing in here is simulated. Two datasets, both real, both already
randomized experiments with real logged outcomes:

1. **An ecommerce landing page test.** 294,478 real visits to a live
   ecommerce site over 22 days, randomly split between an existing page
   and a redesigned one. Outcome: did the visitor convert.
2. **The Cookie Cats gate placement test.** 90,189 real installs of a
   mobile puzzle game, randomly split between a progression gate at
   level 30 and one at level 40. Outcome: did the player come back 1 day
   and 7 days later.

Both tests were genuinely randomized when they ran, which matters,
because it means the causal claims in this project are on real footing,
not the "channel A looks better than channel B, probably" territory
that observational data leaves you in.

## The four things this project actually does

**1. Checks the randomization before trusting the result.**
Every result below is preceded by a sample ratio mismatch (SRM) check,
because a test that did not split the way it was supposed to cannot be
trusted no matter how clean the outcome metric looks. The ecommerce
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
This is the piece that a lot of A/B testing writeups skip entirely. The
ecommerce test has real timestamps, so it is possible to ask: if someone
had checked the p-value every day and stopped the moment it looked
significant, would they have shipped the wrong thing.

![Sequential monitoring](outputs/charts/sequential_monitoring.png)

In this specific run, no. The cumulative p-value never crossed 0.05 at
any point across the 23 days the test ran. That is not a general
guarantee, checking a test daily and stopping early is still a real risk
on other tests, it is just not what happened to bite anyone here. The
code that checks this (`src/sequential_monitoring.py`) is the same code
that would catch it on a future test where the answer is not this clean.

**4. Writes the decision down.**
Three memos live in `docs/`: a pre-test design memo laying out the
hypothesis, minimum detectable effect, sample size, and stopping rule
before results are read, and two results memos, one per test, each
ending in an explicit recommendation. These are written the way they
would actually go to a product or design lead, not as a notebook
someone has to read top to bottom to find the answer.

## The interactive dashboard

`dashboard/index.html` is a real, working dashboard. Double-click it,
it opens in a browser with no server and no dependencies beyond an
internet connection for the charting library. It shows the SRM status
for both tests, the conversion and retention comparisons, and the
day-by-day monitoring chart, all pulled from the same numbers this
project's analysis produced.

A note on Power BI specifically: this project does not include a
`.pbix` file, because Power BI Desktop is not available in the
environment this was built in, and a `.pbix` file without that software
behind it would not actually be real. `dashboard/powerbi_build_guide.md`
explains that plainly and gives the exact steps and DAX measures to
rebuild this dashboard in Power BI in about 10 to 15 minutes, if that
specific file format is what's needed.

## How to run it

```bash
pip install -r requirements.txt
python run_analysis.py
```

That cleans both datasets, runs every statistical test, regenerates
every chart, rewrites `outputs/summary_report.md`, and rebuilds
`dashboard/index.html` with the fresh numbers baked in. Nothing in the
report or dashboard is hand-typed separately from the computation that
produced it.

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
│   └── powerbi_build_guide.md         honest note plus a Power BI rebuild guide
├── outputs/
│   ├── charts/                        generated PNGs
│   └── summary_report.md              generated findings, numbers included
└── run_analysis.py                    runs everything end to end
```

Every module also runs standalone, for example `python src/retention_test.py`,
and prints its own output, useful for checking one piece without
regenerating everything.

## Where the causal claims stop

Both tests were genuinely randomized, so the causal read here stands on
firmer ground than most portfolio projects working from observational
data. That said, two things still deserve a caveat in the same breath as
the results:

- The ecommerce result is a null result, not proof the redesign hurts
  conversion. It means this sample could not distinguish the new page
  from no effect at all, at the size actually observed.
- The Cookie Cats SRM flag does not appear to change the retention_7
  conclusion, given how it lines up with other independent analyses of
  this same test, but it is a real, reportable data quality issue and
  is written up as one rather than quietly worked around.

## Data sources and license

Full source links and column definitions are in `docs/data_dictionary.md`.
Both datasets are public and widely used for A/B testing practice; this
project reads and analyzes them, and is not affiliated with the original
companies involved.
