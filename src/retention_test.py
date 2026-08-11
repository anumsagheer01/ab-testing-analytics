"""
Retention test analysis for the Cookie Cats gate placement experiment.

Two outcome metrics matter here, day 1 and day 7 retention, and they are
tested separately rather than combined, since a change that affects
short-term return behavior does not necessarily affect whether someone
is still around a week later. A bootstrap confidence interval is added
alongside the z-test as a second, distribution-free way of checking the
same conclusion, which matters more here than in the ecommerce test
because retention is a within-player repeated behavior rather than a
single independent conversion event.
"""

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, proportion_confint


def retention_result(df: pd.DataFrame, metric: str) -> dict:
    g30 = df[df["version"] == "gate_30"]
    g40 = df[df["version"] == "gate_40"]

    count = np.array([g30[metric].sum(), g40[metric].sum()])
    nobs = np.array([len(g30), len(g40)])
    stat, p_value = proportions_ztest(count, nobs)

    ci_30 = proportion_confint(g30[metric].sum(), len(g30), method="wilson")
    ci_40 = proportion_confint(g40[metric].sum(), len(g40), method="wilson")

    return {
        "metric": metric,
        "gate_30_n": len(g30),
        "gate_40_n": len(g40),
        "gate_30_rate": g30[metric].mean(),
        "gate_40_rate": g40[metric].mean(),
        "gate_30_ci": ci_30,
        "gate_40_ci": ci_40,
        "absolute_difference": g30[metric].mean() - g40[metric].mean(),
        "z_statistic": stat,
        "p_value": p_value,
        "significant_at_05": p_value < 0.05,
    }


def bootstrap_difference_ci(df: pd.DataFrame, metric: str, n_bootstrap: int = 10000, seed: int = 42) -> dict:
    """
    Resamples each arm with replacement n_bootstrap times, recomputes the
    difference in the metric's mean each time, and reads off the 2.5th
    and 97.5th percentile as a 95% confidence interval on the difference.
    Does not assume a normal distribution the way the z-test does.
    """
    rng = np.random.default_rng(seed)
    g30 = df.loc[df["version"] == "gate_30", metric].to_numpy(dtype=float)
    g40 = df.loc[df["version"] == "gate_40", metric].to_numpy(dtype=float)

    diffs = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        sample_30 = rng.choice(g30, size=len(g30), replace=True)
        sample_40 = rng.choice(g40, size=len(g40), replace=True)
        diffs[i] = sample_30.mean() - sample_40.mean()

    return {
        "metric": metric,
        "mean_difference": diffs.mean(),
        "ci_2.5": np.percentile(diffs, 2.5),
        "ci_97.5": np.percentile(diffs, 97.5),
        "share_of_resamples_favoring_gate_30": (diffs > 0).mean(),
    }


def by_engagement_band(df: pd.DataFrame, metric: str = "retention_7") -> pd.DataFrame:
    """
    Splits players into quartiles by how many rounds they played, then
    checks whether the gate 30 vs gate 40 gap holds up the same way at
    every engagement level, or whether it is really a story about one
    segment of players.
    """
    df = df.copy()
    df["engagement_band"] = pd.qcut(df["sum_gamerounds"], 4, labels=["low", "mid_low", "mid_high", "high"], duplicates="drop")
    result = df.groupby(["engagement_band", "version"])[metric].mean().unstack()
    result["gap"] = result["gate_30"] - result["gate_40"]
    return result


if __name__ == "__main__":
    from data_prep import load_cookie_cats

    df = load_cookie_cats()

    for metric in ["retention_1", "retention_7"]:
        result = retention_result(df, metric)
        print(f"\n{metric}:")
        for k, v in result.items():
            print(f"  {k}: {v}")

        boot = bootstrap_difference_ci(df, metric)
        print(f"  bootstrap 95% CI on the difference: [{boot['ci_2.5']:.4f}, {boot['ci_97.5']:.4f}]")
        print(f"  share of resamples favoring gate_30: {boot['share_of_resamples_favoring_gate_30']:.3f}")

    print("\nRetention_7 by engagement band:")
    print(by_engagement_band(df).round(3))
