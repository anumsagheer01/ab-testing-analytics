"""
Load and clean the two real, already-randomized experiments this project
analyzes.

1. ecommerce landing page test: 294,478 real logged visits to an
   ecommerce site over 22 days in January 2017, randomly split between
   the existing page and a new page design. Outcome: converted (0/1).
   Original source: the "AB Testing" dataset widely used in analytics
   coursework, originally released for A/B test practice.

2. Cookie Cats gate placement test: 90,189 real mobile game installs,
   randomly split between a gate at level 30 and a gate at level 40.
   Outcome: retention_1, retention_7 (did the player come back).
   Original source: Tactile Entertainment, released publicly through
   DataCamp's applied finance and analytics curriculum.

Both are real randomized experiments with real outcomes. Nothing in
either file was generated or altered beyond the cleaning documented
below.
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_ecommerce_raw() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "ecommerce_ab_test.csv", parse_dates=["timestamp"])
    return df


def load_ecommerce_countries() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "ecommerce_ab_countries.csv")


def clean_ecommerce(df: pd.DataFrame) -> pd.DataFrame:
    """
    Two real data quality issues exist in this log and both are handled
    explicitly rather than silently:

    1. 3,893 rows show a group label that does not match the landing
       page that was actually served (control users who somehow got
       new_page, treatment users who somehow got old_page). Those rows
       cannot be trusted to reflect the arm the user was actually
       assigned to, so they are dropped rather than guessed at.
    2. 3,894 user_id values appear more than once in the log, almost
       entirely a byproduct of the mismatched rows above. Duplicates are
       resolved by keeping each user's first logged visit.
    """
    mismatched = (
        ((df["group"] == "treatment") & (df["landing_page"] != "new_page")) |
        ((df["group"] == "control") & (df["landing_page"] != "old_page"))
    )
    clean = df.loc[~mismatched].copy()
    clean = clean.sort_values("timestamp").drop_duplicates(subset="user_id", keep="first")
    return clean.reset_index(drop=True)


def load_cookie_cats() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "cookie_cats_ab_test.csv")
    df["retention_1"] = df["retention_1"].astype(bool)
    df["retention_7"] = df["retention_7"].astype(bool)
    return df


if __name__ == "__main__":
    raw = load_ecommerce_raw()
    clean = clean_ecommerce(raw)
    print(f"Ecommerce test: {len(raw):,} raw rows, {len(clean):,} after cleaning")
    print(clean["group"].value_counts())

    cats = load_cookie_cats()
    print(f"\nCookie Cats test: {len(cats):,} players")
    print(cats["version"].value_counts())
