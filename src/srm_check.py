"""
Sample ratio mismatch (SRM) check.

Before trusting any result from a randomized test, the first question to
answer is whether the randomization actually produced the split it was
supposed to produce. If a 50/50 test comes back 51/49 with a large
enough sample, that is a signal something in the assignment or logging
pipeline is broken, and every downstream metric from that test is
suspect until the mismatch is explained.

This is a chi-square goodness-of-fit test against the expected split,
not a test of the outcome metric itself.
"""

import pandas as pd
from scipy.stats import chisquare


def srm_check(group_counts: dict, expected_ratio: dict = None, alpha: float = 0.01) -> dict:
    """
    group_counts: e.g. {"control": 145274, "treatment": 145310}
    expected_ratio: e.g. {"control": 0.5, "treatment": 0.5}. Defaults to
    an even split across whatever keys are in group_counts.

    alpha defaults to 0.01 rather than 0.05 for this specific check.
    An SRM check runs on every single test regardless of what the test
    is measuring, so a looser threshold would flag a false alarm on a
    meaningful fraction of perfectly healthy tests just from chance.
    """
    groups = list(group_counts.keys())
    observed = [group_counts[g] for g in groups]
    total = sum(observed)

    if expected_ratio is None:
        expected_ratio = {g: 1 / len(groups) for g in groups}
    expected = [expected_ratio[g] * total for g in groups]

    chi2, p_value = chisquare(observed, f_exp=expected)
    return {
        "groups": groups,
        "observed": observed,
        "expected": expected,
        "chi2_statistic": chi2,
        "p_value": p_value,
        "flagged": p_value < alpha,
        "alpha": alpha,
    }


def format_srm_result(result: dict, test_name: str) -> str:
    lines = [f"SRM check for {test_name}:"]
    for g, obs, exp in zip(result["groups"], result["observed"], result["expected"]):
        lines.append(f"  {g}: observed {obs:,}, expected {exp:,.0f}")
    lines.append(f"  chi-square p-value: {result['p_value']:.4f}")
    if result["flagged"]:
        lines.append(f"  FLAGGED at alpha={result['alpha']}: split differs from expected more than chance would explain.")
    else:
        lines.append(f"  Not flagged at alpha={result['alpha']}: split is consistent with the intended randomization.")
    return "\n".join(lines)


if __name__ == "__main__":
    from data_prep import load_ecommerce_raw, load_cookie_cats

    raw = load_ecommerce_raw()
    counts = raw["group"].value_counts().to_dict()
    result = srm_check(counts)
    print(format_srm_result(result, "ecommerce landing page test (raw, before cleaning)"))

    print()
    cats = load_cookie_cats()
    counts2 = cats["version"].value_counts().to_dict()
    result2 = srm_check(counts2)
    print(format_srm_result(result2, "Cookie Cats gate placement test"))
