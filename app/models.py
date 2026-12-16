"""API giriş/çıkış şemaları."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .money import VALID_VAT_RATES


class ProductInput(BaseModel):
    """Tek bir ürünün satış senaryosu. Tüm tutarlar TL'dir."""

    name: str | None = Field(None, max_length=200, description="Ürün adı (isteğe bağlı)")
    marketplace: str = Field("trendyol", description="trendyol ya da hepsiburada")
    category: str | None = Field(None, description="Komisyon oranı için kategori anahtarı")
    commission_rate: Decimal | None = Field(None, ge=0, lt=100, description="Komisyon %, verilirse kategoriyi ezer")
    sale_price: Decimal = Field(gt=0, description="Satış fiyatı (KDV dahil)")
    product_cost: Decimal = Field(ge=0, description="Ürün alış maliyeti")
    cost_includes_vat: bool = Field(True, description="Alış maliyeti KDV dahil mi?")
    vat_rate: Decimal = Field(Decimal("20"), description="Ürünün KDV oranı: 0, 1, 10 ya da 20")
    desi: Decimal | None = Field(None, gt=0, le=500, description="Kargo desisi")
    shipping_cost: Decimal | None = Field(None, ge=0, description="Kargo ücreti (KDV dahil), desi yerine")
    return_shipping_cost: Decimal | None = Field(None, ge=0, description="İade kargo ücreti, boşsa gidişle aynı")
    return_rate: Decimal = Field(Decimal("0"), ge=0, lt=100, description="Beklenen iade oranı %")
    packaging_cost: Decimal = Field(Decimal("0"), ge=0, description="Ambalaj maliyeti (KDV dahil)")
    other_costs: Decimal = Field(Decimal("0"), ge=0, description="Reklam vb. birim başı diğer giderler (KDV dahil)")
    apply_ecommerce_withholding: bool = Field(True, description="%1 e-ticaret stopajı uygulansın mı?")
    quantity: int = Field(1, ge=1, le=1_000_000, description="Adet (toplamlar için)")

    @field_validator("vat_rate")
    @classmethod
    def _valid_vat(cls, value: Decimal) -> Decimal:
        if value not in VALID_VAT_RATES:
            raise ValueError("KDV oranı 0, 1, 10 ya da 20 olmalı")
        return value

    @model_validator(mode="after")
    def _shipping_given(self) -> "ProductInput":
        if self.desi is None and self.shipping_cost is None:
            raise ValueError("Kargo için desi ya da shipping_cost verilmeli")
        return self


class Line(BaseModel):
    label: str
    gross: Decimal
    net: Decimal
    vat: Decimal


class ProfitReport(BaseModel):
    name: str | None
    marketplace: str
    commission_rate: Decimal
    sale_price: Decimal
    lines: list[Line]
    vat_payable: Decimal = Field(description="Ödenecek KDV (negatifse devreden KDV)")
    unit_profit: Decimal = Field(description="İade hariç, satılan birim başı vergi öncesi kâr")
    return_rate: Decimal
    return_loss: Decimal = Field(description="İade edilen sipariş başı zarar (net)")
    expected_profit_per_order: Decimal = Field(description="İadeler dahil sipariş başı beklenen kâr")
    margin_percent: Decimal = Field(description="Kârın KDV hariç satışa oranı")
    roi_percent: Decimal | None = Field(description="Kârın KDV hariç maliyete oranı")
    ecommerce_withholding: Decimal
    payout: Decimal = Field(description="Pazaryerinden sipariş başı yatacak tutar (hakediş)")
    quantity: int
    total_profit: Decimal
    is_profitable: bool


class PriceSuggestionRequest(BaseModel):
    product: ProductInput
    target_margin_percent: Decimal | None = Field(None, gt=-100, lt=100)
    target_profit: Decimal | None = None
    rounding: Literal["kurus", "99"] = "kurus"

    @model_validator(mode="after")
    def _one_target(self) -> "PriceSuggestionRequest":
        if (self.target_margin_percent is None) == (self.target_profit is None):
            raise ValueError("target_margin_percent ya da target_profit'ten yalnızca biri verilmeli")
        return self


class PriceSuggestion(BaseModel):
    suggested_price: Decimal
    report: ProfitReport


class BatchRequest(BaseModel):
    products: list[ProductInput] = Field(min_length=1, max_length=1000)


class BatchResponse(BaseModel):
    reports: list[ProfitReport]
    total_profit: Decimal
    profitable_count: int
    unprofitable_count: int


class CompareRequest(BaseModel):
    product: ProductInput
    marketplaces: list[str] | None = None


class CompareResponse(BaseModel):
    reports: list[ProfitReport]
    best_marketplace: str
