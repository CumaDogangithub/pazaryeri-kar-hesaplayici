"""E-ticaret stopajı ve pazaryeri hakedişi.

1 Ocak 2025'ten itibaren pazaryerleri, satıcılara yaptıkları ödemelerden KDV hariç
satış tutarı üzerinden %1 gelir/kurumlar vergisi stopajı keser. Bu tutar satıcının
yıllık vergisinden mahsup edildiği için kârı azaltmaz, nakit akışını etkiler.
"""

from __future__ import annotations

from decimal import Decimal

from .money import ZERO, money, pct

ECOMMERCE_WITHHOLDING_RATE = Decimal("1")


def ecommerce_withholding(sale_net: Decimal, rate: Decimal = ECOMMERCE_WITHHOLDING_RATE, enabled: bool = True) -> Decimal:
    if not enabled:
        return ZERO
    return money(pct(sale_net, rate))


def marketplace_payout(
    sale_gross: Decimal,
    commission_gross: Decimal,
    shipping_gross: Decimal,
    service_fee_gross: Decimal,
    withholding: Decimal,
) -> Decimal:
    """Pazaryerinin sipariş başı satıcıya yatıracağı tutar.

    Kargo ve hizmet bedelinin pazaryeri tarafından hakedişten kesildiği varsayılır.
    """
    return money(sale_gross - commission_gross - shipping_gross - service_fee_gross - withholding)
