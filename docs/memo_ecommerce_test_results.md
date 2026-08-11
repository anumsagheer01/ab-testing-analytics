# Results memo: new landing page test

**To:** product and design leads
**Re:** decision on the new landing page redesign
**Status:** test complete, decision recommended below

## Bottom line

**Do not ship the new page.** The test found no statistically significant
difference in conversion rate, and the point estimate that does exist
favors the existing page, not the redesign.

## What we found

- Sample ratio check passed (p = 0.89): the 50/50 split behaved as
  intended, so the numbers below can be trusted at face value.
- Control (existing page): 12.04% conversion, 145,274 visitors.
- Treatment (new page): 11.88% conversion, 145,310 visitors.
- Difference: -0.16 percentage points, p = 0.190. Not significant at
  the pre-registered alpha = 0.05 threshold.
- The direction (control ahead of treatment) held in 2 of 3 countries
  checked individually (US and Canada; the UK leaned the other way by a
  small, also non-significant margin), so this is not one region's
  result getting averaged away by another region's noise.

## Did we have enough sample to trust this

Given the sample size actually collected (roughly 145,000 per arm), this
test had strong power to detect a 1-point difference and reasonable
power down to about half a point. The observed difference (0.16 points)
is well inside the range this test would have called "no meaningful
difference" even with a larger sample. This was not an underpowered null
result; it is a real null result at the effect sizes worth caring about.

## Would checking this test daily have changed the call

No. Recomputing the cumulative p-value at the end of each of the 23 days
the test ran, it never crossed 0.05. A team watching this test daily and
stopping the moment they saw significance would have made the same
correct call on day 5 that the full test confirms on day 22, in this
specific case. That is not a guarantee for every future test; it is
simply what happened here, and the code to check it again on the next
test lives in `src/sequential_monitoring.py`.

## Recommendation

Keep the existing page. If there is still appetite to improve
conversion, the next test should target a change with a larger expected
effect, since detecting anything smaller than about a 1-point lift on
this site's traffic needs on the order of 34,000 visitors per arm and
multiple days of runway. A redesign this close to the existing page's
performance is not worth re-testing with a bigger sample; a more
differentiated change is a better use of the next test slot.
