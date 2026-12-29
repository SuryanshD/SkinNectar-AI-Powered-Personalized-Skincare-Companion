import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def form(**overrides):
    data = {"skin_type": "Combination", "price_range": "100",
            "skin_concern1": "Acne", "skin_concern2": "Dryness"}
    data.update(overrides)
    return data


def test_home_page(client):
    assert client.get("/").status_code == 200


def test_recommend_returns_grouped_products(client):
    resp = client.post("/recommend", data=form())
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"Cleanser", "Face Mask", "Treatment", "Eye cream", "Moisturizer", "Sun protect"}
    assert all(p["price"] <= 100 for cat in body.values() for p in cat)


@pytest.mark.parametrize("overrides", [
    {"price_range": ""},          # used to crash with int('')
    {"price_range": "abc"},
    {"price_range": "-5"},
    {"skin_type": "Scaly"},       # used to crash with KeyError
    {"skin_concern1": "Freckles", "skin_concern2": ""},
])
def test_bad_input_is_a_400_with_a_message(client, overrides):
    resp = client.post("/recommend", data=form(**overrides))
    assert resp.status_code == 400
    assert resp.get_json()["error"]
