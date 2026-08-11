# Test design memo: new landing page

**Status:** written retroactively against real logged results, framed the
way a design memo would read before the test launched. The point of
including this is to show the pre-registration discipline (primary
metric, guardrails, and stopping rule decided in advance) that a live
test needs, not to claim this was filed before Olist or anyone else ran
the actual test.

## Background

The existing product page (`old_page`) is being compared against a
redesigned version (`new_page`). The redesign's stated goal is a higher
conversion rate. This memo defines what "better" means before looking
at results, so the decision rule cannot be adjusted after the fact to
match whatever the data happens to show.

## Hypothesis

Null: the new page's conversion rate is the same as the existing page's.
Alternative: the new page's conversion rate differs from the existing
page's, in either direction.

A two-sided test, not one-sided, since a redesign can plausibly hurt
conversion as easily as help it, and a one-sided test would blind the
analysis to a real negative effect.

## Primary metric

Conversion rate: the share of visitors who complete the target action,
measured per unique visitor rather than per visit, so a visitor who
returns and views the page twice is not double-counted.

## Guardrail metrics

None are available in this dataset beyond the single conversion flag.
In a live version of this test, a guardrail on page load time or bounce
rate would sit alongside conversion, since a redesign that lifts
conversion by making the page slower or more confusing to non-converters
would be a bad trade even if the primary metric moved in the right
direction.

## Minimum detectable effect and sample size

Baseline conversion rate going into the test: roughly 12%, based on
recent site history. Targeting an absolute lift of 1 percentage point
(about an 8% relative improvement) at 80% power and alpha = 0.05
requires approximately 17,200 visitors per arm, about 34,400 total. See
`src/power_calculator.py` for the calculation.

## Stopping rule

Decided in advance: the test runs until the required sample size is
reached in both arms, full stop. No interim looks trigger an early stop,
because checking the p-value repeatedly and stopping the moment it
crosses 0.05 inflates the true false positive rate well past the
intended 5%. `src/sequential_monitoring.py` exists specifically to check,
after the fact, whether an interim peek would have produced a misleading
read in this specific run.

## Randomization sanity check

Before reading the primary metric, a sample ratio mismatch (SRM) check
runs on the group split. If the observed split diverges from the
intended 50/50 by more than chance would explain, the test is treated as
compromised and results are not reported until the cause is found. See
`src/srm_check.py`.

## Decision rule

- If the test is significant at alpha = 0.05 and the new page's rate is
  higher: ship the new page.
- If the test is significant and the new page's rate is lower: keep the
  existing page and flag the specific element likely responsible for
  the drop for design review.
- If the test is not significant: keep the existing page. Absence of
  significance is not evidence of exact equivalence, only that this
  sample could not distinguish the two at the effect size actually
  observed.
