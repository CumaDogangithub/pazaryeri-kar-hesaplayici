import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_calculate(client, base_product):
    response = client.post("/api/calculate", json={**base_product, "return_rate": "10"})
    assert response.status_code == 200
    data = response.json()
    assert data["expected_profit_per_order"] == "296.00"
    assert data["payout"] == "998.00"
    assert len(data["lines"]) == 7


def test_validation_error(client, base_product):
    response = client.post("/api/calculate", json={**base_product, "vat_rate": "18"})
    assert response.status_code == 422


def test_unknown_marketplace_is_404(client, base_product):
    response = client.post("/api/calculate", json={**base_product, "marketplace": "amazon"})
    assert response.status_code == 404
    assert "Bilinmeyen pazaryeri" in response.json()["detail"]


def test_list_marketplaces(client):
    data = client.get("/api/marketplaces").json()
    assert [m["key"] for m in data] == ["trendyol", "hepsiburada"]
    assert client.get("/api/marketplaces/hepsiburada").json()["service_fee"] == "6"
    assert client.get("/api/marketplaces/n11").status_code == 404


def test_batch(client, base_product):
    payload = {"products": [base_product, {**base_product, "sale_price": "650"}]}
    data = client.post("/api/calculate/batch", json=payload).json()
    assert data["profitable_count"] == 1
    assert data["unprofitable_count"] == 1
    assert len(data["reports"]) == 2


def test_batch_csv(client, base_product):
    response = client.post("/api/calculate/batch.csv", json={"products": [{**base_product, "name": "Kulaklık"}]})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    text = response.content.decode("utf-8")
    assert text.startswith("﻿Ürün;Pazaryeri")
    assert "Kulaklık;trendyol;1200,00" in text


def test_compare(client, base_product):
    data = client.post("/api/compare", json={"product": base_product}).json()
    assert {r["marketplace"] for r in data["reports"]} == {"trendyol", "hepsiburada"}
    # Hepsiburada: elektronik %8, hizmet bedeli 6 TL -> daha kârlı
    assert data["best_marketplace"] == "hepsiburada"


def test_suggest_price(client, base_product):
    data = client.post("/api/suggest-price", json={"product": base_product, "target_margin_percent": "30"}).json()
    assert float(data["report"]["margin_percent"]) >= 30


def test_suggest_price_needs_one_target(client, base_product):
    assert client.post("/api/suggest-price", json={"product": base_product}).status_code == 422


def test_unreachable_target_is_422(client, base_product):
    response = client.post(
        "/api/suggest-price",
        json={"product": {**base_product, "commission_rate": "90"}, "target_margin_percent": "20"},
    )
    assert response.status_code == 422


def test_ui_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Pazaryeri Kâr Hesaplayıcı" in response.text
    assert client.get("/static/app.js").status_code == 200
