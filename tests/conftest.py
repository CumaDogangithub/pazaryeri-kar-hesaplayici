from decimal import Decimal
from pathlib import Path

import pytest

from app.marketplaces import default_marketplaces, load_marketplaces

TEST_DATA = Path(__file__).parent / "data" / "test_marketplaces.json"


@pytest.fixture(autouse=True)
def test_marketplaces(monkeypatch):
    monkeypatch.setenv("PAZARYERI_DATA", str(TEST_DATA))
    default_marketplaces.cache_clear()
    yield load_marketplaces(TEST_DATA)
    default_marketplaces.cache_clear()


@pytest.fixture
def trendyol(test_marketplaces):
    return test_marketplaces["trendyol"]


@pytest.fixture
def base_product() -> dict:
    """1200 TL'ye (KDV dahil) satılan, 600 TL'ye (KDV dahil) alınan elektronik ürün."""
    return {
        "marketplace": "trendyol",
        "category": "elektronik",
        "sale_price": "1200",
        "product_cost": "600",
        "shipping_cost": "60",
    }


def D(value) -> Decimal:
    return Decimal(str(value))
