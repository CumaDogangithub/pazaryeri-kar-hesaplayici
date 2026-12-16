from fastapi import APIRouter
from fastapi.responses import Response

from ..csv_export import reports_to_csv
from ..marketplaces import default_marketplaces, get_marketplace
from ..models import BatchRequest, BatchResponse, CompareRequest, CompareResponse
from ..money import ZERO
from ..report import build_report

router = APIRouter(prefix="/api", tags=["toplu"])


@router.post("/calculate/batch", response_model=BatchResponse)
def calculate_batch(request: BatchRequest) -> BatchResponse:
    """Birden çok ürünü tek istekte hesaplar."""
    reports = [build_report(p) for p in request.products]
    profitable = sum(1 for r in reports if r.is_profitable)
    return BatchResponse(
        reports=reports,
        total_profit=sum((r.total_profit for r in reports), ZERO),
        profitable_count=profitable,
        unprofitable_count=len(reports) - profitable,
    )


@router.post("/calculate/batch.csv")
def calculate_batch_csv(request: BatchRequest) -> Response:
    """Toplu hesaplamayı CSV olarak indirir (noktalı virgül ayraçlı, Excel uyumlu)."""
    reports = [build_report(p) for p in request.products]
    return Response(
        content=reports_to_csv(reports),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="kar-raporu.csv"'},
    )


@router.post("/compare", response_model=CompareResponse)
def compare(request: CompareRequest) -> CompareResponse:
    """Aynı ürünü farklı pazaryerlerinde karşılaştırır."""
    keys = request.marketplaces or list(default_marketplaces())
    reports = []
    for key in keys:
        mp = get_marketplace(key)
        product = request.product.model_copy(update={"marketplace": mp.key})
        reports.append(build_report(product, mp))
    best = max(reports, key=lambda r: r.expected_profit_per_order)
    return CompareResponse(reports=reports, best_marketplace=best.marketplace)
