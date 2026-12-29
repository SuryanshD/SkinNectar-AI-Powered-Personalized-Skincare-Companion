import pandas as pd
import pytest

from skinnectar.recommender import CATEGORIES, load_products, recommend


def product(name, label="Moisturizer", price=30, rank=4.0, ingredients="water", **skin):
    row = {"Label": label, "brand": "B", "name": name, "price": price, "rank": rank,
           "ingredients": ingredients, "URL": f"https://example.com/{name}"}
    for t in ("Combination", "Dry", "Normal", "Oily", "Sensitive"):
        row[t] = skin.get(t, 1)
    return row


@pytest.fixture
def products():
    return pd.DataFrame([
        product("cheap-acne", price=20, rank=4.5, ingredients="Water, Salicylic Acid"),
        product("pricey-acne", price=90, rank=5.0, ingredients="salicylic acid, glycerin"),
        product("not-for-oily", price=25, rank=4.9, ingredients="Salicylic Acid", Oily=0),
        product("unrelated", price=15, rank=5.0, ingredients="Water, Glycerin"),
        product("low-rated-acne", price=10, rank=3.0, ingredients="SALICYLIC ACID",
                label="Cleanser"),
        product("hydrator", price=40, rank=4.2, ingredients="Sodium Hyaluronate, Water"),
        product("vit-c", price=35, rank=4.0, ingredients="Ascorbic Acid (Vitamin C)"),
    ])


def names(result):
    return [p["name"] for cat in result.values() for p in cat]


def test_filters_by_skin_type_price_and_ingredient(products):
    result = recommend(products, "Oily", 50, ["acne"])
    # Excludes: too expensive, not for oily skin, no matching ingredient.
    assert sorted(names(result)) == ["cheap-acne", "low-rated-acne"]


def test_every_category_is_present_and_grouped(products):
    result = recommend(products, "Normal", 100, ["acne"])
    assert list(result) == list(CATEGORIES)
    assert [p["name"] for p in result["Moisturizer"]] == ["pricey-acne", "not-for-oily", "cheap-acne"]
    assert [p["name"] for p in result["Cleanser"]] == ["low-rated-acne"]


def test_sorted_by_rating_highest_first(products):
    moist = recommend(products, "Normal", 100, ["acne"])["Moisturizer"]
    ranks = [p["rank"] for p in moist]
    assert ranks == sorted(ranks, reverse=True)


def test_ingredient_synonyms_are_matched(products):
    # Dryness: label names it "sodium hyaluronate", not "hyaluronic acid".
    assert "hydrator" in names(recommend(products, "Dry", 100, ["dryness"]))
    # Dullness used to map to "vitamin C + E acid", which matched nothing.
    assert "vit-c" in names(recommend(products, "Dry", 100, ["dullness"]))


def test_two_concerns_union(products):
    got = names(recommend(products, "Dry", 100, ["acne", "dryness"]))
    assert "hydrator" in got and "cheap-acne" in got


def test_per_category_limit(products):
    result = recommend(products, "Normal", 100, ["acne"], per_category=1)
    assert len(result["Moisturizer"]) == 1


@pytest.mark.parametrize("kwargs", [
    {"skin_type": "Scaly", "max_price": 50, "concerns": ["acne"]},
    {"skin_type": "Dry", "max_price": -1, "concerns": ["acne"]},
    {"skin_type": "Dry", "max_price": 50, "concerns": ["freckles"]},
])
def test_invalid_input_raises(products, kwargs):
    with pytest.raises(ValueError):
        recommend(products, **kwargs)


def test_real_dataset_loads_and_every_concern_matches_something():
    data = load_products()
    assert len(data) == 1472
    assert data["name"].is_unique
    for concern in ("acne", "dryness", "hyperpigmentation", "wrinkles",
                    "dark spots", "uneven texture", "dullness"):
        assert names(recommend(data, "Normal", 400, [concern])), concern
