"""Hedef kâr marjı ya da tutarı için satış fiyatı önerir."""

from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

from .marketplaces import MarketplaceConfig, get_marketplace
from .models import ProductInput, ProfitReport
from .money import CENT
from .report import build_report

MAX_PRICE = Decimal("10000000")
ITERATIONS = 80


class TargetUnreachableError(ValueError):
    pass


def _metric(report: ProfitReport, use_margin: bool) -> Decimal:
    return report.margin_percent if use_margin else report.expected_profit_per_order


def _round(price: Decimal, rounding: str) -> Decimal:
    if rounding == "99":
        # 123.40 -> 123.99, 123.995 -> 124.99
        whole = price.to_integral_value(rounding=ROUND_FLOOR)
        candidate = whole + Decimal("0.99")
        return candidate if candidate >= price else candidate + 1
    return price.quantize(CENT, rounding=ROUND_CEILING)


def suggest_price(
    product: ProductInput,
    target_margin_percent: Decimal | None = None,
    target_profit: Decimal | None = None,
    rounding: str = "kurus",
    mp: MarketplaceConfig | None = None,
) -> tuple[Decimal, ProfitReport]:
    """Hedefe ulaşan en düşük satış fiyatını ikiye bölme yöntemiyle bulur.

    Kâr, fiyat arttıkça monoton arttığı için arama güvenlidir.
    """
    if (target_margin_percent is None) == (target_profit is None):
        raise ValueError("Hedef marj ya da hedef kârdan yalnızca biri verilmeli")
    mp = mp or get_marketplace(product.marketplace)
    use_margin = target_margin_percent is not None
    target = target_margin_percent if use_margin else target_profit

    def at(price: Decimal) -> ProfitReport:
        return build_report(product.model_copy(update={"sale_price": price}), mp)

    lo, hi = CENT, Decimal("1")
    while _metric(at(hi), use_margin) < target:
        lo, hi = hi, hi * 2
        if hi > MAX_PRICE:
            raise TargetUnreachableError("Bu hedefe makul bir fiyatla ulaşılamıyor (komisyon ve giderleri kontrol edin)")

    for _ in range(ITERATIONS):
        mid = (lo + hi) / 2
        if _metric(at(mid), use_margin) >= target:
            hi = mid
        else:
            lo = mid
        if hi - lo < Decimal("0.001"):
            break

    price = _round(hi, rounding)
    # Yuvarlama sonrası kuruş hataları için birkaç kuruş yukarı kontrol
    report = at(price)
    step = Decimal("1") if rounding == "99" else CENT
    for _ in range(100):
        if _metric(report, use_margin) >= target:
            break
        price += step
        report = at(price)
    return price, report
