from decimal import Decimal

import pytest

from app.marketplaces import DEFAULT_DATA_FILE, UnknownMarketplaceError, get_marketplace, load_marketplaces


def test_loads_sample_data_file():
    registry = load_marketplaces(DEFAULT_DATA_FILE)
    assert {"trendyol", "hepsiburada"} <= set(registry)
    assert registry["trendyol"].name == "Trendyol"
    assert all(mp.shipping for mp in registry.values())


def test_commission_by_category(trendyol):
    assert trendyol.commission_rate("elektronik") == Decimal("10")
    assert trendyol.commission_rate("ELEKTRONIK ") == Decimal("10")
    assert trendyol.commission_rate("bilinmeyen") == Decimal("15")
    assert trendyol.commission_rate(None) == Decimal("15")


@pytest.mark.parametrize(
    "desi, cost",
    [("0.5", "60"), ("2", "60"), ("2.1", "90"), ("10", "120"), ("11", "126"), ("12.5", "138")],
)
def test_shipping_by_desi(trendyol, desi, cost):
    assert trendyol.shipping_cost(Decimal(desi)) == Decimal(cost)


def test_shipping_rejects_zero_desi(trendyol):
    with pytest.raises(ValueError):
        trendyol.shipping_cost(Decimal("0"))


def test_unknown_marketplace(test_marketplaces):
    with pytest.raises(UnknownMarketplaceError):
        get_marketplace("amazon", test_marketplaces)
    assert get_marketplace(" Trendyol", test_marketplaces).key == "trendyol"
