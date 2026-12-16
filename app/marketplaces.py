"""Pazaryeri ayarları: komisyon oranları, hizmet bedeli ve desi'ye göre kargo tablosu."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

DEFAULT_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "marketplaces.json"


class UnknownMarketplaceError(KeyError):
    pass


@dataclass(frozen=True)
class ShippingTier:
    max_desi: Decimal
    cost: Decimal  # KDV dahil


@dataclass(frozen=True)
class MarketplaceConfig:
    key: str
    name: str
    default_commission_rate: Decimal
    commission_rates: dict[str, Decimal] = field(default_factory=dict)
    service_fee: Decimal = Decimal("0")  # sipariş başı, KDV dahil
    shipping: tuple[ShippingTier, ...] = ()
    shipping_per_extra_desi: Decimal = Decimal("0")

    def commission_rate(self, category: str | None) -> Decimal:
        if category is None:
            return self.default_commission_rate
        return self.commission_rates.get(category.strip().lower(), self.default_commission_rate)

    def shipping_cost(self, desi: Decimal) -> Decimal:
        """Desi'ye göre KDV dahil kargo ücreti.

        Tablodaki en büyük kademeyi aşan her desi için ``shipping_per_extra_desi`` eklenir.
        """
        if desi <= 0:
            raise ValueError("Desi pozitif olmalı")
        if not self.shipping:
            raise ValueError(f"{self.name} için kargo tablosu tanımlı değil")
        for tier in self.shipping:
            if desi <= tier.max_desi:
                return tier.cost
        last = self.shipping[-1]
        extra = (desi - last.max_desi).to_integral_value(rounding="ROUND_CEILING")
        return last.cost + extra * self.shipping_per_extra_desi

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "name": self.name,
            "default_commission_rate": str(self.default_commission_rate),
            "commission_rates": {k: str(v) for k, v in self.commission_rates.items()},
            "service_fee": str(self.service_fee),
            "shipping": [{"max_desi": str(t.max_desi), "cost": str(t.cost)} for t in self.shipping],
            "shipping_per_extra_desi": str(self.shipping_per_extra_desi),
        }


def _parse(key: str, raw: dict) -> MarketplaceConfig:
    tiers = tuple(
        sorted(
            (ShippingTier(Decimal(t["max_desi"]), Decimal(t["cost"])) for t in raw.get("shipping", [])),
            key=lambda t: t.max_desi,
        )
    )
    return MarketplaceConfig(
        key=key,
        name=raw.get("name", key),
        default_commission_rate=Decimal(raw["default_commission_rate"]),
        commission_rates={k.lower(): Decimal(v) for k, v in raw.get("commission_rates", {}).items()},
        service_fee=Decimal(raw.get("service_fee", "0")),
        shipping=tiers,
        shipping_per_extra_desi=Decimal(raw.get("shipping_per_extra_desi", "0")),
    )


def load_marketplaces(path: str | Path | None = None) -> dict[str, MarketplaceConfig]:
    """JSON dosyasından pazaryeri ayarlarını yükler.

    Yol verilmezse ``PAZARYERI_DATA`` ortam değişkenine, o da yoksa
    ``data/marketplaces.json`` dosyasına bakılır.
    """
    file = Path(path or os.environ.get("PAZARYERI_DATA") or DEFAULT_DATA_FILE)
    raw = json.loads(file.read_text(encoding="utf-8"))
    return {key: _parse(key, value) for key, value in raw.items() if not key.startswith("_")}


@lru_cache(maxsize=1)
def default_marketplaces() -> dict[str, MarketplaceConfig]:
    return load_marketplaces()


def get_marketplace(key: str, registry: dict[str, MarketplaceConfig] | None = None) -> MarketplaceConfig:
    registry = registry if registry is not None else default_marketplaces()
    try:
        return registry[key.strip().lower()]
    except KeyError:
        raise UnknownMarketplaceError(
            f"Bilinmeyen pazaryeri: {key}. Geçerli değerler: {', '.join(sorted(registry))}"
        ) from None
