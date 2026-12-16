from fastapi import APIRouter

from ..models import PriceSuggestion, PriceSuggestionRequest
from ..pricing import suggest_price

router = APIRouter(prefix="/api", tags=["fiyatlama"])


@router.post("/suggest-price", response_model=PriceSuggestion)
def suggest(request: PriceSuggestionRequest) -> PriceSuggestion:
    """Hedef marj (%) ya da hedef kâr (TL) için en düşük satış fiyatını önerir."""
    price, report = suggest_price(
        request.product,
        target_margin_percent=request.target_margin_percent,
        target_profit=request.target_profit,
        rounding=request.rounding,
    )
    return PriceSuggestion(suggested_price=price, report=report)
