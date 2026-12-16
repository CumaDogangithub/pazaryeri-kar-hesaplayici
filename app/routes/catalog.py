from fastapi import APIRouter

from ..marketplaces import default_marketplaces, get_marketplace

router = APIRouter(prefix="/api", tags=["ayarlar"])


@router.get("/marketplaces")
def list_marketplaces() -> list[dict]:
    """Tanımlı pazaryerleri ve komisyon/kargo tabloları."""
    return [mp.to_dict() for mp in default_marketplaces().values()]


@router.get("/marketplaces/{key}")
def marketplace_detail(key: str) -> dict:
    return get_marketplace(key).to_dict()
