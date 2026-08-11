# Results memo: gate placement test (Cookie Cats)

**To:** product and game design leads
**Re:** decision on moving the first gate from level 30 to level 40
**Status:** test complete, decision recommended below

## Bottom line

**Keep the gate at level 30. Do not move it to level 40.** Day 7
retention, the metric that matters more for long-term player value, is
significantly higher with the gate at level 30, and the effect is
concentrated among the players worth keeping the most.

## What we found

- Sample ratio check flagged (p = 0.0086): the 44,700 / 45,489 split is
  measurably off the intended 50/50, more than chance alone would
  explain. This does not appear to change the retention_7 conclusion
  below, but it is worth raising with whoever owns the assignment
  pipeline for this test, since an SRM flag on one test is reason to
  check whether other concurrent tests share the same issue.
- Day 1 retention: gate_30 44.8%, gate_40 44.2%, p = 0.074. Not
  significant at alpha = 0.05, though close enough to be worth watching
  if a related change is tested again.
- Day 7 retention: gate_30 19.0%, gate_40 18.2%, p = 0.0016. Significant.
  A bootstrap confidence interval on the difference (not dependent on
  the normal approximation the z-test uses) gives [0.3, 1.3] percentage
  points, consistent with the z-test.
- The gap is not uniform across players. Split into quartiles by rounds
  played: the least-engaged quartile shows essentially no gap (-0.1
  points), while the most-engaged quartile shows a 2.5 point gap in
  gate_30's favor. The players this change would affect most are
  precisely the ones a game most wants to keep.

## Why day 7, not day 1, is the number to act on

Day 1 retention is noisy and close to the threshold; day 7 is where the
signal is clear. That pattern fits a simple story: forcing a short break
earlier in a player's first session gives them a reason to come back
later that week, rather than burning through content early and having
nothing pulling them back by day 7. This is consistent with what other
public analyses of this exact test have found.

## Recommendation

Do not move the gate to level 40. If there's a business reason driving
interest in a later gate (more free content before a monetization
prompt, for instance), that tradeoff should be made explicitly, with the
Day 7 retention cost stated in the same conversation, not discovered
after the change has already shipped. Before running a related test,
fix the SRM issue in the assignment pipeline first; a flagged test
that still supports the intended conclusion this time is not a
guarantee the same tolerance holds on a test with a smaller effect
size.
