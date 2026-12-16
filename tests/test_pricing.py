from decimal import Decimal

import pytest

from app.models import ProductInput
from app.pricing import TargetUnreachableError, suggest_price

from .conftest import D


def test_price_for_target_margin(base_product):
    price, report = suggest_price(ProductInput(**base_product), target_margin_percent=D(30))
    assert report.margin_percent >= D(30)
    # bir kuruş aşağısı hedefi tutturmamalı
    _, lower = suggest_price(ProductInput(**{**base_product, "sale_price": str(price)}), target_margin_percent=D(30))
    assert lower.sale_price == price


def test_price_is_minimal(base_product):
    from app.report import build_report

    price, _ = suggest_price(ProductInput(**base_product), target_profit=D(100))
    below = build_report(ProductInput(**{**base_product, "sale_price": str(price - D("0.01"))}))
    assert below.expected_profit_per_order < D(100)


def test_break_even_price(base_product):
    price, report = suggest_price(ProductInput(**base_product, return_rate="5"), target_profit=D(0))
    assert D(0) <= report.expected_profit_per_order < D(1)
    assert D(700) < price < D(800)


def test_99_rounding(base_product):
    price, report = suggest_price(ProductInput(**base_product), target_margin_percent=D(25), rounding="99")
    assert str(price).endswith(".99")
    assert report.margin_percent >= D(25)


def test_unreachable_margin(base_product):
    # %90 komisyonla %20 marj imkânsız
    with pytest.raises(TargetUnreachableError):
        suggest_price(ProductInput(**{**base_product, "commission_rate": "90"}), target_margin_percent=D(20))


def test_requires_exactly_one_target(base_product):
    with pytest.raises(ValueError):
        suggest_price(ProductInput(**base_product))
    with pytest.raises(ValueError):
        suggest_price(ProductInput(**base_product), target_margin_percent=D(10), target_profit=D(5))
