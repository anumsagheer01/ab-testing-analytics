# Data dictionary

Both datasets below are real, already-randomized experiments with real
logged outcomes. Nothing in either file was generated or simulated.

## ecommerce_ab_test.csv

294,478 rows. A real ecommerce site's landing page test log, spanning
January 2 to January 24, 2017 (22 days). Widely used in analytics
coursework as a live A/B test practice dataset.

| column | description |
|---|---|
| user_id | unique visitor id |
| timestamp | when the visit was logged, to the microsecond |
| group | control or treatment, the arm this visitor was randomly assigned to |
| landing_page | old_page or new_page, which page was actually served |
| converted | 1 if the visitor completed the target action, 0 otherwise |

**Known data quality issue, handled in `src/data_prep.py`:** 3,893 rows
show a group label that does not match the page actually served (a
control-labeled row served new_page, or a treatment-labeled row served
old_page). These rows are dropped rather than guessed at, since there is
no way to know which arm those visitors were truly meant to be in.
3,894 user_id values appear more than once, almost entirely a byproduct
of the same issue; duplicates are resolved by keeping each user's first
logged visit.

## ecommerce_ab_countries.csv

290,584 rows. Maps each user_id in the test above to a country (US, UK,
or CA), used for the by-country breakdown in `src/conversion_test.py`.

## cookie_cats_ab_test.csv

90,189 rows. Real player-level results from Cookie Cats, a mobile puzzle
game by Tactile Entertainment, testing whether moving the game's first
progression gate from level 30 to level 40 changes player retention.
Released publicly through DataCamp's applied data science curriculum.

| column | description |
|---|---|
| userid | unique player id |
| version | gate_30 (control) or gate_40 (treatment), which arm the player was randomly assigned to |
| sum_gamerounds | number of game rounds played in the first 14 days after install |
| retention_1 | true if the player returned 1 day after installing |
| retention_7 | true if the player returned 7 days after installing |

**Known data quality note:** the group split (44,700 gate_30 vs. 45,489
gate_40) is measurably off 50/50 (SRM check p = 0.0086, see
`src/srm_check.py`). It does not appear to change the retention_7
conclusion, but it is flagged and reported rather than ignored.

## Sources

- Ecommerce test: originally released for A/B test analysis practice.
  Widely mirrored, for example
  https://github.com/EbraamMaher/Analyze-A-B-Test-Results-Udacity
- Cookie Cats test: from Tactile Entertainment, distributed through
  DataCamp's "Mobile Games A/B Testing with Cookie Cats" project. For
  example https://github.com/K-Ashik/Mobile-Game-A-B-Testing
