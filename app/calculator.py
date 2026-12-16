"""Satılan bir birimin kâr ve KDV dökümü (iade hariç)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .marketplaces import MarketplaceConfig
from .models import ProductInput
from .money import HUNDRED, SERVICE_VAT_RATE, ZERO, Amount, money, pct


@dataclass(frozen=True)
class UnitBreakdown:
    commission_rate: Decimal
    sale: Amount
    cost: Amount
    commission: Amount
    shipping: Amount
    service_fee: Amount
    packaging: Amount
    other: Amount

    @property
    def expenses(self) -> list[tuple[str, Amount]]:
        return [
            ("Ürün maliyeti", self.cost),
            ("Komisyon", self.commission),
            ("Kargo", self.shipping),
            ("Hizmet bedeli", self.service_fee),
            ("Ambalaj", self.packaging),
            ("Diğer giderler", self.other),
        ]

    @property
    def input_vat(self) -> Decimal:
        return sum((a.vat for _, a in self.expenses), ZERO)

    @property
    def vat_payable(self) -> Decimal:
        """Satışta hesaplanan KDV - giderlerde ödenen (indirilecek) KDV."""
        return self.sale.vat - self.input_vat

    @property
    def profit(self) -> Decimal:
        """KDV hariç satış - KDV hariç giderler (gelir vergisi öncesi)."""
        return self.sale.net - sum((a.net for _, a in self.expenses), ZERO)

    @property
    def margin_percent(self) -> Decimal:
        return money(self.profit / self.sale.net * HUNDRED) if self.sale.net else ZERO


def resolve_shipping(inp: ProductInput, mp: MarketplaceConfig) -> Decimal:
    if inp.shipping_cost is not None:
        return inp.shipping_cost
    assert inp.desi is not None  # model doğrulaması garanti eder
    return mp.shipping_cost(inp.desi)


def calculate_unit(inp: ProductInput, mp: MarketplaceConfig) -> UnitBreakdown:
    commission_rate = inp.commission_rate if inp.commission_rate is not None else mp.commission_rate(inp.category)

    if inp.cost_includes_vat:
        cost = Amount.from_gross(inp.product_cost, inp.vat_rate)
    else:
        cost = Amount.from_net(inp.product_cost, inp.vat_rate)

    return UnitBreakdown(
        commission_rate=commission_rate,
        sale=Amount.from_gross(inp.sale_price, inp.vat_rate),
        cost=cost,
        # Komisyon KDV dahil satış fiyatı üzerinden hesaplanır; faturası %20 KDV içerir.
        commission=Amount.from_gross(pct(inp.sale_price, commission_rate), SERVICE_VAT_RATE),
        shipping=Amount.from_gross(resolve_shipping(inp, mp), SERVICE_VAT_RATE),
        service_fee=Amount.from_gross(mp.service_fee, SERVICE_VAT_RATE),
        packaging=Amount.from_gross(inp.packaging_cost, SERVICE_VAT_RATE),
        other=Amount.from_gross(inp.other_costs, SERVICE_VAT_RATE),
    )
