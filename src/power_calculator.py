"""
Reusable sample size and power calculator for the next test this project
recommends, so a future decision to test something is scoped with real
numbers before anyone commits budget or engineering time to it.
"""

import numpy as np
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


def required_sample_size(baseline_rate: float, minimum_detectable_lift: float, power: float = 0.8, alpha: float = 0.05) -> dict:
    """
    Sample size per arm needed to detect an absolute lift of
    minimum_detectable_lift on top of baseline_rate, at the given power
    and significance level, two-sided two-proportion test.
    """
    p1 = baseline_rate
    p2 = baseline_rate + minimum_detectable_lift
    effect_size = proportion_effectsize(p1, p2)
    analysis = NormalIndPower()
    n_per_arm = analysis.solve_power(effect_size=effect_size, power=power, alpha=alpha, ratio=1.0, alternative="two-sided")
    return {
        "baseline_rate": p1,
        "target_rate": p2,
        "absolute_lift": minimum_detectable_lift,
        "relative_lift_pct": minimum_detectable_lift / p1 * 100,
        "power": power,
        "alpha": alpha,
        "required_n_per_arm": int(np.ceil(n_per_arm)),
        "required_n_total": int(np.ceil(n_per_arm)) * 2,
    }


def estimate_test_duration_days(required_n_total: int, historical_daily_volume: float) -> float:
    return required_n_total / historical_daily_volume


def achieved_power(baseline_rate: float, observed_lift: float, n_per_arm: int, alpha: float = 0.05) -> float:
    """
    The inverse question: given the sample size a test actually ran with,
    what power did it have to detect the lift it observed. Useful after
    the fact, when a non-significant result needs to be read as either
    'probably no effect' or 'underpowered to tell either way.'
    """
    effect_size = proportion_effectsize(baseline_rate, baseline_rate + observed_lift)
    analysis = NormalIndPower()
    return analysis.solve_power(effect_size=effect_size, nobs1=n_per_arm, alpha=alpha, ratio=1.0, alternative="two-sided")


if __name__ == "__main__":
    result = required_sample_size(baseline_rate=0.12, minimum_detectable_lift=0.01)
    print("Sample size to detect a 1 point lift over a 12% baseline:")
    for k, v in result.items():
        print(f"  {k}: {v}")

    days = estimate_test_duration_days(result["required_n_total"], historical_daily_volume=13000)
    print(f"\nAt 13,000 visits per day, that test needs about {days:.1f} days.")

    power = achieved_power(baseline_rate=0.1204, observed_lift=-0.0016, n_per_arm=145000)
    print(f"\nPower this test actually had to detect the -0.16 point difference it observed: {power:.3f}")
