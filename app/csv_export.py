"""Rapor listesini Excel'de doğrudan açılabilen CSV'ye çevirir."""

from __future__ import annotations

import csv
import io

from .models import ProfitReport

COLUMNS = [
    ("Ürün", lambda r: r.name or ""),
    ("Pazaryeri", lambda r: r.marketplace),
    ("Satış fiyatı", lambda r: r.sale_price),
    ("Komisyon %", lambda r: r.commission_rate),
    ("Birim kâr", lambda r: r.unit_profit),
    ("İade oranı %", lambda r: r.return_rate),
    ("Beklenen kâr/sipariş", lambda r: r.expected_profit_per_order),
    ("Marj %", lambda r: r.margin_percent),
    ("ROI %", lambda r: r.roi_percent if r.roi_percent is not None else ""),
    ("Ödenecek KDV", lambda r: r.vat_payable),
    ("Hakediş", lambda r: r.payout),
    ("Adet", lambda r: r.quantity),
    ("Toplam kâr", lambda r: r.total_profit),
]


def _cell(value) -> str:
    # Türkçe Excel ondalık ayırıcı olarak virgül bekler
    return str(value).replace(".", ",") if not isinstance(value, str) else value


def reports_to_csv(reports: list[ProfitReport]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";", lineterminator="\r\n")
    writer.writerow([name for name, _ in COLUMNS])
    for report in reports:
        writer.writerow([_cell(getter(report)) for _, getter in COLUMNS])
    return "﻿" + buffer.getvalue()  # BOM: Excel'in UTF-8'i tanıması için
