from decimal import Decimal

from app.models import ProductInput
from app.payout import ecommerce_withholding, marketplace_payout
from app.report import build_report
from app.returns import break_even_return_rate, expected_profit_per_order, return_loss

from .conftest import D


def test_return_loss_and_expected_profit():
    assert return_loss(D(50), D(50), D(5)) == D(105)
    assert expected_profit_per_order(D(340), D(100), D(10)) == D(296)
    assert expected_profit_per_order(D(340), D(100), D(0)) == D(340)


def test_break_even_return_rate():
    assert break_even_return_rate(D(340), D(100)) == D("77.27")
    assert break_even_return_rate(D(-5), D(100)) is None


def test_withholding_and_payout():
    assert ecommerce_withholding(D(1000)) == D(10)
    assert ecommerce_withholding(D(1000), enabled=False) == D(0)
    assert marketplace_payout(D(1200), D(120), D(60), D(12), D(10)) == D(998)


def test_full_report(base_product):
    report = build_report(ProductInput(**base_product, return_rate="10", quantity=50, name="Kulaklık"))
    assert report.name == "Kulaklık"
    assert report.unit_profit == D(340)
    assert report.return_loss == D(100)
    assert report.expected_profit_per_order == D(296)
    assert report.margin_percent == D("29.60")
    assert report.roi_percent == D("59.20")
    assert report.ecommerce_withholding == D(10)
    assert report.payout == D(998)
    assert report.total_profit == D(14800)
    assert report.is_profitable
    assert [line.label for line in report.lines][:3] == ["Satış", "Ürün maliyeti", "Komisyon"]


def test_custom_return_shipping(base_product):
    report = build_report(ProductInput(**base_product, return_rate="10", return_shipping_cost="120"))
    assert report.return_loss == D(150)


def test_loss_making_product(base_product):
    report = build_report(ProductInput(**{**base_product, "sale_price": "650"}))
    assert not report.is_profitable
    assert report.expected_profit_per_order < 0


def test_zero_cost_has_no_roi(base_product):
    assert build_report(ProductInput(**{**base_product, "product_cost": "0"})).roi_percent is None
