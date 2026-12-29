"""Rule-based skincare recommender over the Sephora product table.

A product is recommended when it suits the chosen skin type, costs no more than
the budget, and lists an ingredient known to address one of the chosen concerns.
Results are grouped by category and ordered by customer rating.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "cosmetic_pre.csv"

SKIN_TYPES = ("Combination", "Dry", "Normal", "Oily", "Sensitive")
CATEGORIES = ("Cleanser", "Face Mask", "Treatment", "Eye cream", "Moisturizer", "Sun protect")

# Each concern maps to the ingredient that addresses it, plus the names that
# ingredient goes by on ingredient labels (INCI names). Matching only the
# common name misses most products: for example, 79 products list
# "hyaluronic acid" but 496 list "sodium hyaluronate".
CONCERN_INGREDIENTS: dict[str, tuple[str, ...]] = {
    "acne": ("salicylic acid",),
    "dryness": ("hyaluronic acid", "sodium hyaluronate"),
    "hyperpigmentation": ("vitamin c", "ascorbic acid", "ascorbyl"),
    "wrinkles": ("retinol", "retinyl"),
    "dark spots": ("niacinamide",),
    "uneven texture": ("glycolic acid",),
    "dullness": ("vitamin c", "ascorbic acid", "ascorbyl", "vitamin e", "tocopherol"),
}


def load_products(path: Path = DATA_PATH) -> pd.DataFrame:
    """Read the preprocessed product table (one row per product)."""
    return pd.read_csv(path, encoding="utf-8-sig")


def _ingredient_pattern(concerns: list[str]) -> str | None:
    terms = sorted({t for c in concerns for t in CONCERN_INGREDIENTS.get(c.lower(), ())})
    if not terms:
        return None
    # Escape each term so characters like '+' or '(' are matched literally.
    return "|".join(re.escape(t) for t in terms)


def recommend(
    products: pd.DataFrame,
    skin_type: str,
    max_price: float,
    concerns: list[str],
    per_category: int | None = None,
) -> dict[str, list[dict]]:
    """Return matching products grouped by category, highest rated first.

    Raises ValueError for an unknown skin type, a negative budget, or concerns
    that map to no ingredient.
    """
    if skin_type not in SKIN_TYPES:
        raise ValueError(f"Unknown skin type {skin_type!r}; expected one of {', '.join(SKIN_TYPES)}")
    if max_price < 0:
        raise ValueError("max_price must not be negative")
    pattern = _ingredient_pattern(concerns)
    if pattern is None:
        raise ValueError(f"No known ingredient for concerns {concerns!r}")

    mask = (
        (products[skin_type] == 1)
        & (products["price"] <= max_price)
        & products["ingredients"].str.contains(pattern, case=False, regex=True, na=False)
    )
    matches = products.loc[mask].sort_values("rank", ascending=False, kind="stable")
    columns = ["Label", "brand", "name", "price", "rank", "ingredients", "URL"]

    grouped: dict[str, list[dict]] = {}
    for category in CATEGORIES:
        rows = matches.loc[matches["Label"] == category, columns]
        if per_category is not None:
            rows = rows.head(per_category)
        grouped[category] = rows.to_dict(orient="records")
    return grouped
