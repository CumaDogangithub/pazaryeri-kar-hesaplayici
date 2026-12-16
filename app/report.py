"""Tüm hesapları birleştirip ``ProfitReport`` üretir."""

from __future__ import annotations

from .calculator import calculate_unit
from .marketplaces import MarketplaceConfig, get_marketplace
from .models import Line, ProductInput, ProfitReport
from .money import HUNDRED, SERVICE_VAT_RATE, Amount, money
from .payout import ecommerce_withholding, marketplace_payout
from .returns import expected_profit_per_order, return_loss


def build_report(inp: ProductInput, mp: MarketplaceConfig | None = None) -> ProfitReport:
    mp = mp or get_marketplace(inp.marketplace)
    unit = calculate_unit(inp, mp)

    return_shipping = (
        Amount.from_gross(inp.return_shipping_cost, SERVICE_VAT_RATE)
        if inp.return_shipping_cost is not None
        else unit.shipping
    )
    loss = return_loss(unit.shipping.net, return_shipping.net, unit.packaging.net)
    expected = expected_profit_per_order(unit.profit, loss, inp.return_rate)

    withholding = ecommerce_withholding(unit.sale.net, enabled=inp.apply_ecommerce_withholding)
    payout = marketplace_payout(
        unit.sale.gross, unit.commission.gross, unit.shipping.gross, unit.service_fee.gross, withholding
    )

    lines = [Line(label="Satış", gross=unit.sale.gross, net=unit.sale.net, vat=unit.sale.vat)]
    lines += [Line(label=label, gross=a.gross, net=a.net, vat=a.vat) for label, a in unit.expenses]

    return ProfitReport(
        name=inp.name,
        marketplace=mp.key,
        commission_rate=unit.commission_rate,
        sale_price=unit.sale.gross,
        lines=lines,
        vat_payable=unit.vat_payable,
        unit_profit=unit.profit,
        return_rate=inp.return_rate,
        return_loss=loss,
        expected_profit_per_order=expected,
        margin_percent=money(expected / unit.sale.net * HUNDRED),
        roi_percent=money(expected / unit.cost.net * HUNDRED) if unit.cost.net else None,
        ecommerce_withholding=withholding,
        payout=payout,
        quantity=inp.quantity,
        total_profit=money(expected * inp.quantity),
        is_profitable=expected > 0,
    )
