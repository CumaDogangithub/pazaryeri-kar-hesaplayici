"""Para ve KDV yardımcıları."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
ZERO = Decimal("0")
HUNDRED = Decimal("100")
SERVICE_VAT_RATE = Decimal("20")  # komisyon, kargo, hizmet bedeli ve ambalaj faturalarındaki KDV
VALID_VAT_RATES = (Decimal("0"), Decimal("1"), Decimal("10"), Decimal("20"))


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def pct(value: Decimal, rate: Decimal) -> Decimal:
    return value * rate / HUNDRED


@dataclass(frozen=True)
class Amount:
    """KDV dahil bir tutarın net ve KDV bileşenleri."""

    gross: Decimal
    net: Decimal
    vat: Decimal

    @classmethod
    def from_gross(cls, gross: Decimal, vat_rate: Decimal) -> "Amount":
        gross = money(gross)
        net = money(gross / (1 + vat_rate / HUNDRED))
        return cls(gross=gross, net=net, vat=gross - net)

    @classmethod
    def from_net(cls, net: Decimal, vat_rate: Decimal) -> "Amount":
        net = money(net)
        vat = money(pct(net, vat_rate))
        return cls(gross=net + vat, net=net, vat=vat)

    @classmethod
    def zero(cls) -> "Amount":
        return cls(ZERO, ZERO, ZERO)
