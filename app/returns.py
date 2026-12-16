"""İadelerin kâra etkisi.

Bir sipariş ``r`` olasılıkla iade edilir. İade edilen siparişte ürün geri gelir
(tekrar satılabilir kabul edilir), komisyon iade edilir; satıcı ise gidiş ve dönüş
kargosunu ve ambalajı kaybeder.

    beklenen sipariş başı kâr = (1 - r) * birim kâr - r * iade zararı
"""

from __future__ import annotations

from decimal import Decimal

from .money import HUNDRED, money


def return_loss(shipping_net: Decimal, return_shipping_net: Decimal, packaging_net: Decimal) -> Decimal:
    """İade edilen bir siparişte satıcının KDV hariç zararı."""
    return money(shipping_net + return_shipping_net + packaging_net)


def expected_profit_per_order(unit_profit: Decimal, loss_per_return: Decimal, return_rate_percent: Decimal) -> Decimal:
    if not (0 <= return_rate_percent < 100):
        raise ValueError("İade oranı 0 ile 100 arasında olmalı")
    r = return_rate_percent / HUNDRED
    return money((1 - r) * unit_profit - r * loss_per_return)


def break_even_return_rate(unit_profit: Decimal, loss_per_return: Decimal) -> Decimal | None:
    """Beklenen kârı sıfırlayan iade oranı (%). Birim kâr zaten negatifse None."""
    if unit_profit <= 0:
        return None
    return money(unit_profit / (unit_profit + loss_per_return) * HUNDRED)
