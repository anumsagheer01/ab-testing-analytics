"""
Sequential monitoring on real chronological data.

The ecommerce test has real timestamps spanning 22 days, which makes it
possible to ask a question a static end-of-test readout cannot answer:
if someone had checked this test's p-value every single day and stopped
the moment it crossed 0.05, would they have made a mistake.

This is the real mechanism behind "peeking" risk in A/B testing. Checking
a test repeatedly and stopping at the first significant-looking day
inflates the true false positive rate well above the nominal 5%, because
each daily check is another chance for random noise to cross the
threshold. Recomputing the cumulative p-value at the end of each real
calendar day and tracking whether it ever dips below 0.05 shows whether
that risk would have actually bitten in this specific test.
"""

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest


def daily_cumulative_significance(clean_df: pd.DataFrame, min_n_per_arm: int = 30) -> pd.DataFrame:
    df = clean_df.copy()
    df["day"] = df["timestamp"].dt.date

    daily = df.groupby(["day", "group"])["converted"].agg(["sum", "count"]).reset_index()
    pivot = daily.pivot(index="day", columns="group", values=["sum", "count"]).fillna(0)
    pivot.columns = ["_".join(c) for c in pivot.columns]
    pivot = pivot.sort_index()

    for col in ["sum_treatment", "count_treatment", "sum_control", "count_control"]:
        pivot[f"cum_{col}"] = pivot[col].cumsum()

    p_values = []
    for _, row in pivot.iterrows():
        n_t, n_c = row["cum_count_treatment"], row["cum_count_control"]
        if min(n_t, n_c) < min_n_per_arm:
            p_values.append(np.nan)
            continue
        count = np.array([row["cum_sum_treatment"], row["cum_sum_control"]])
        nobs = np.array([n_t, n_c])
        _, p = proportions_ztest(count, nobs)
        p_values.append(p)

    pivot["cumulative_p_value"] = p_values
    pivot["cumulative_treatment_rate"] = pivot["cum_sum_treatment"] / pivot["cum_count_treatment"]
    pivot["cumulative_control_rate"] = pivot["cum_sum_control"] / pivot["cum_count_control"]
    return pivot.reset_index()


def daily_point_estimates(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Non-cumulative, single-day conversion rate per arm, to show how noisy a single day looks on its own."""
    df = clean_df.copy()
    df["day"] = df["timestamp"].dt.date
    daily = df.groupby(["day", "group"])["converted"].mean().reset_index()
    return daily.pivot(index="day", columns="group", values="converted").reset_index()


def peeking_risk_summary(monitoring_df: pd.DataFrame) -> dict:
    valid = monitoring_df.dropna(subset=["cumulative_p_value"])
    ever_significant = (valid["cumulative_p_value"] < 0.05).any()
    days_significant = int((valid["cumulative_p_value"] < 0.05).sum())
    return {
        "days_monitored": len(valid),
        "days_would_have_shown_significance": days_significant,
        "ever_crossed_threshold": bool(ever_significant),
        "final_p_value": float(valid["cumulative_p_value"].iloc[-1]),
    }


if __name__ == "__main__":
    from data_prep import load_ecommerce_raw, clean_ecommerce

    raw = load_ecommerce_raw()
    clean = clean_ecommerce(raw)

    monitoring = daily_cumulative_significance(clean)
    print(monitoring[["day", "cum_count_treatment", "cum_count_control", "cumulative_p_value"]].round(4).to_string(index=False))

    print("\nPeeking risk summary:")
    for k, v in peeking_risk_summary(monitoring).items():
        print(f"  {k}: {v}")
