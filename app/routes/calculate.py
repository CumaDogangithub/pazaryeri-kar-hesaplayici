from fastapi import APIRouter

from ..models import ProductInput, ProfitReport
from ..report import build_report

router = APIRouter(prefix="/api", tags=["hesaplama"])


@router.post("/calculate", response_model=ProfitReport)
def calculate(product: ProductInput) -> ProfitReport:
    """Tek ürün için net kâr, KDV ve hakediş dökümü."""
    return build_report(product)
