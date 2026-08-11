"""
Conversion test analysis for the ecommerce landing page experiment.

Runs the primary two-proportion z-test on the cleaned data, then checks
whether the result holds up consistently across countries, since a
result that only shows up in one segment and reverses in another is a
different, more cautious story than a result that holds everywhere.
"""

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, proportion_confint


def primary_result(clean_df: pd.DataFrame) -> dict:
    ctrl = clean_df[clean_df["group"] == "control"]
    trt = clean_df[clean_df["group"] == "treatment"]

    count = np.array([trt["converted"].sum(), ctrl["converted"].sum()])
    nobs = np.array([len(trt), len(ctrl)])
    stat, p_value = proportions_ztest(count, nobs)

    ci_t = proportion_confint(trt["converted"].sum(), len(trt), method="wilson")
    ci_c = proportion_confint(ctrl["converted"].sum(), len(ctrl), method="wilson")

    return {
        "control_n": len(ctrl),
        "treatment_n": len(trt),
        "control_rate": ctrl["converted"].mean(),
        "treatment_rate": trt["converted"].mean(),
        "control_ci": ci_c,
        "treatment_ci": ci_t,
        "absolute_difference": trt["converted"].mean() - ctrl["converted"].mean(),
        "z_statistic": stat,
        "p_value": p_value,
        "significant_at_05": p_value < 0.05,
    }


def by_country(clean_df: pd.DataFrame, countries_df: pd.DataFrame) -> pd.DataFrame:
    merged = clean_df.merge(countries_df, on="user_id", how="left")
    rows = []
    for country, group in merged.groupby("country"):
        ctrl = group[group["group"] == "control"]
        trt = group[group["group"] == "treatment"]
        if len(ctrl) < 100 or len(trt) < 100:
            continue
        count = np.array([trt["converted"].sum(), ctrl["converted"].sum()])
        nobs = np.array([len(trt), len(ctrl)])
        _, p_value = proportions_ztest(count, nobs)
        rows.append({
            "country": country,
            "control_n": len(ctrl),
            "treatment_n": len(trt),
            "control_rate": ctrl["converted"].mean(),
            "treatment_rate": trt["converted"].mean(),
            "difference": trt["converted"].mean() - ctrl["converted"].mean(),
            "p_value": p_value,
        })
    return pd.DataFrame(rows).sort_values("country").reset_index(drop=True)


if __name__ == "__main__":
    from data_prep import load_ecommerce_raw, load_ecommerce_countries, clean_ecommerce

    raw = load_ecommerce_raw()
    clean = clean_ecommerce(raw)
    countries = load_ecommerce_countries()

    result = primary_result(clean)
    print("Primary result:")
    for k, v in result.items():
        print(f"  {k}: {v}")

    print("\nBy country:")
    print(by_country(clean, countries).round(4).to_string(index=False))
