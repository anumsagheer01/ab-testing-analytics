"""
Chart generation for both experiments. Each function takes an
already-computed dataframe or dict and writes one PNG.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "outputs" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["font.size"] = 11

BLUE = "#4C72B0"
RED = "#C44E52"
GREEN = "#55A868"


def plot_conversion_result(result: dict, path: str = "ecommerce_conversion_result.png"):
    labels = ["Control\n(existing page)", "Treatment\n(new page)"]
    rates = [result["control_rate"], result["treatment_rate"]]
    cis = [result["control_ci"], result["treatment_ci"]]
    errors = [[rates[i] - cis[i][0] for i in range(2)], [cis[i][1] - rates[i] for i in range(2)]]

    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    bars = ax.bar(labels, rates, yerr=errors, capsize=6, color=[BLUE, RED], width=0.5)
    for bar, rate in zip(bars, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, rate + 0.006, f"{rate:.2%}", ha="center", fontweight="bold")

    sig_text = "Statistically significant" if result["significant_at_05"] else "Not statistically significant"
    ax.set_title(f"Conversion rate: control vs. new page\np = {result['p_value']:.3f} ({sig_text})")
    ax.set_ylabel("Conversion rate")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(OUT_DIR / path, dpi=150)
    plt.close(fig)


def plot_monitoring(monitoring_df: pd.DataFrame, path: str = "sequential_monitoring.png"):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 8), sharex=True)

    ax1.plot(monitoring_df["day"], monitoring_df["cumulative_treatment_rate"] * 100, label="Treatment (cumulative)", color=RED, linewidth=2)
    ax1.plot(monitoring_df["day"], monitoring_df["cumulative_control_rate"] * 100, label="Control (cumulative)", color=BLUE, linewidth=2)
    ax1.set_ylabel("Cumulative conversion rate (%)")
    ax1.legend(loc="upper right", fontsize=9)
    ax1.set_title("Cumulative conversion rate by day, both arms")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.plot(monitoring_df["day"], monitoring_df["cumulative_p_value"], color="#333333", linewidth=2, marker="o", markersize=3)
    ax2.axhline(0.05, color=RED, linestyle="--", linewidth=1.2, label="alpha = 0.05")
    ax2.set_ylabel("Cumulative p-value")
    ax2.set_xlabel("Date")
    ax2.legend(loc="upper right", fontsize=9)
    ax2.set_title("If this test had been checked and stopped daily")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")

    fig.tight_layout()
    fig.savefig(OUT_DIR / path, dpi=150)
    plt.close(fig)


def plot_retention_comparison(results: list, path: str = "cookie_cats_retention.png"):
    fig, axes = plt.subplots(1, len(results), figsize=(5.5 * len(results), 5.5))
    if len(results) == 1:
        axes = [axes]

    for ax, result in zip(axes, results):
        labels = ["gate_30", "gate_40"]
        rates = [result["gate_30_rate"], result["gate_40_rate"]]
        cis = [result["gate_30_ci"], result["gate_40_ci"]]
        errors = [[rates[i] - cis[i][0] for i in range(2)], [cis[i][1] - rates[i] for i in range(2)]]

        bars = ax.bar(labels, rates, yerr=errors, capsize=6, color=[GREEN, RED], width=0.5)
        for bar, rate in zip(bars, rates):
            ax.text(bar.get_x() + bar.get_width() / 2, rate + max(rates) * 0.02, f"{rate:.1%}", ha="center", fontweight="bold")

        sig = "significant" if result["significant_at_05"] else "not significant"
        ax.set_title(f"{result['metric']}\np = {result['p_value']:.4f} ({sig})")
        ax.set_ylabel("Retention rate")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle("Player retention: gate at level 30 vs. gate at level 40", y=1.04, fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT_DIR / path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_engagement_band_gap(band_df: pd.DataFrame, path: str = "retention_by_engagement.png"):
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    x = np.arange(len(band_df))
    width = 0.35

    ax.bar(x - width / 2, band_df["gate_30"] * 100, width, label="gate_30", color=GREEN)
    ax.bar(x + width / 2, band_df["gate_40"] * 100, width, label="gate_40", color=RED)

    ax.set_xticks(x)
    ax.set_xticklabels(band_df.index, rotation=0)
    ax.set_ylabel("Day 7 retention (%)")
    ax.set_xlabel("Engagement quartile (by rounds played)")
    ax.set_title("The gate-30 retention advantage grows with player engagement")
    ax.legend()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(OUT_DIR / path, dpi=150)
    plt.close(fig)


def plot_sample_size_curve(baseline_rate: float, path: str = "sample_size_vs_mde.png"):
    from power_calculator import required_sample_size

    lifts = np.arange(0.0025, 0.03, 0.0015)
    sizes = [required_sample_size(baseline_rate, lift)["required_n_total"] for lift in lifts]

    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.plot(lifts * 100, sizes, linewidth=2, color=RED)
    ax.set_xlabel("Minimum detectable absolute lift (percentage points)")
    ax.set_ylabel("Required total sample size")
    ax.set_title(f"Sample size needed to detect a lift over a {baseline_rate:.1%} baseline")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(OUT_DIR / path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    from data_prep import load_ecommerce_raw, clean_ecommerce, load_cookie_cats
    from conversion_test import primary_result
    from sequential_monitoring import daily_cumulative_significance
    from retention_test import retention_result, by_engagement_band

    raw = load_ecommerce_raw()
    clean = clean_ecommerce(raw)
    result = primary_result(clean)
    plot_conversion_result(result)

    monitoring = daily_cumulative_significance(clean)
    plot_monitoring(monitoring)

    plot_sample_size_curve(baseline_rate=result["control_rate"])

    cats = load_cookie_cats()
    r1 = retention_result(cats, "retention_1")
    r7 = retention_result(cats, "retention_7")
    plot_retention_comparison([r1, r7])

    band_df = by_engagement_band(cats)
    plot_engagement_band_gap(band_df)

    print(f"Charts written to {OUT_DIR}")
