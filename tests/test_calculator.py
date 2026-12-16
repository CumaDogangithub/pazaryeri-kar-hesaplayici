from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.calculator import calculate_unit
from app.models import ProductInput

from .conftest import D


def test_unit_breakdown(trendyol, base_product):
    unit = calculate_unit(ProductInput(**base_product), trendyol)
    assert (unit.sale.net, unit.sale.vat) == (D(1000), D(200))
    assert (unit.cost.net, unit.cost.vat) == (D(500), D(100))
    # %10 komisyon, KDV dahil fiyat üzerinden: 120 TL (100 + 20 KDV)
    assert (unit.commission.gross, unit.commission.net) == (D(120), D(100))
    assert (unit.shipping.net, unit.service_fee.net) == (D(50), D(10))
    assert unit.profit == D(340)
    assert unit.margin_percent == D("34.00")


def test_vat_payable(trendyol, base_product):
    unit = calculate_unit(ProductInput(**base_product), trendyol)
    assert unit.input_vat == D(132)
    assert unit.vat_payable == D(68)


def test_cost_without_vat(trendyol, base_product):
    unit = calculate_unit(ProductInput(**base_product, cost_includes_vat=False), trendyol)
    assert unit.cost.net == D(600) and unit.cost.vat == D(120)


def test_commission_override(trendyol, base_product):
    unit = calculate_unit(ProductInput(**{**base_product, "commission_rate": "25"}), trendyol)
    assert unit.commission_rate == D(25)
    assert unit.commission.gross == D(300)


def test_desi_shipping(trendyol, base_product):
    product = {**base_product, "desi": "4"}
    del product["shipping_cost"]
    unit = calculate_unit(ProductInput(**product), trendyol)
    assert unit.shipping.gross == D(90)


def test_low_vat_product(trendyol, base_product):
    unit = calculate_unit(ProductInput(**{**base_product, "vat_rate": "10", "sale_price": "110", "product_cost": "55"}), trendyol)
    assert unit.sale.net == D(100)
    # giderlerdeki %20 KDV, satıştaki %10 KDV'yi aşar: devreden KDV
    assert unit.vat_payable < 0


@pytest.mark.parametrize(
    "override",
    [
        {"sale_price": "0"},
        {"vat_rate": "18"},
        {"shipping_cost": None},
        {"commission_rate": "100"},
        {"product_cost": "-1"},
    ],
)
def test_invalid_input(base_product, override):
    with pytest.raises(ValidationError):
        ProductInput(**{**base_product, **override})
