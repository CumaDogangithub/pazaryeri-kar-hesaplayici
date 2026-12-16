"""FastAPI uygulaması."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .marketplaces import UnknownMarketplaceError
from .routes import batch, calculate, catalog, pricing

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="Pazaryeri Kâr Hesaplayıcı",
    description="Trendyol ve Hepsiburada satıcıları için komisyon, kargo, KDV ve iade dahil net kâr hesabı.",
    version=__version__,
)

app.include_router(calculate.router)
app.include_router(catalog.router)
app.include_router(batch.router)
app.include_router(pricing.router)


@app.exception_handler(UnknownMarketplaceError)
async def _unknown_marketplace(request: Request, exc: UnknownMarketplaceError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": exc.args[0]})


@app.exception_handler(ValueError)
async def _value_error(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.get("/health", tags=["sistem"])
def health() -> dict:
    return {"status": "ok", "version": __version__}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
