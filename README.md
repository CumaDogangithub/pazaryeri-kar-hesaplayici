# Pazaryeri Kâr Hesaplayıcı

Trendyol ve Hepsiburada satıcıları için **gerçek net kârı** hesaplayan FastAPI servisi ve web arayüzü.

Satış fiyatından komisyonu, kargoyu, hizmet bedelini, ambalajı ve ürün maliyetini düşer; KDV'yi **hesaplanan / indirilecek** olarak ayırır; iade oranının beklenen kâra etkisini, %1 e-ticaret stopajını ve pazaryerinden yatacak hakedişi gösterir. İstersen tersinden de çalışır: "%25 marj için bu ürünü kaça satmalıyım?"

## Özellikler

- Kategoriye göre komisyon (ya da elle oran), desi'ye göre kargo ücreti
- Satış ve tüm giderlerde KDV dahil / hariç / KDV dökümü; ödenecek ya da devreden KDV
- İade oranı: iade edilen siparişte gidiş + dönüş kargo ve ambalaj kaybı
- %1 e-ticaret stopajı ve sipariş başı hakediş
- Hedef marj ya da hedef kâr için **fiyat önerisi** (kuruşa ya da ,99'a yuvarlama)
- Aynı ürünü **pazaryerleri arasında karşılaştırma**
- Toplu hesaplama ve **Excel uyumlu CSV** çıktısı
- Para hesapları `Decimal` ile, kuruş hassasiyetinde

## Çalıştırma

```bash
git clone https://github.com/CumaDogangithub/pazaryeri-kar-hesaplayici.git
cd pazaryeri-kar-hesaplayici
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

- Arayüz: http://127.0.0.1:8000
- API belgeleri (Swagger): http://127.0.0.1:8000/docs

## API

| Yöntem | Yol | Açıklama |
| --- | --- | --- |
| `POST` | `/api/calculate` | Tek ürün için kâr raporu |
| `POST` | `/api/calculate/batch` | Toplu hesaplama ve özet |
| `POST` | `/api/calculate/batch.csv` | Toplu hesaplamayı CSV indir |
| `POST` | `/api/compare` | Aynı ürünü pazaryerleri arasında karşılaştır |
| `POST` | `/api/suggest-price` | Hedef marj/kâr için fiyat öner |
| `GET` | `/api/marketplaces` | Komisyon ve kargo tabloları |

Örnek istek:

```bash
curl -X POST http://127.0.0.1:8000/api/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bluetooth kulaklık",
    "marketplace": "trendyol",
    "category": "elektronik",
    "sale_price": "799.90",
    "product_cost": "350",
    "desi": "2",
    "return_rate": "5"
  }'
```

## Hesap mantığı

| Kalem | Nasıl hesaplanır |
| --- | --- |
| Satış (net) | Satış fiyatı ÷ (1 + ürün KDV oranı) |
| Komisyon | KDV dahil satış fiyatı × komisyon oranı; faturası %20 KDV içerir |
| Kargo, hizmet bedeli, ambalaj, diğer | KDV dahil girilir, %20 KDV ayrılır |
| Birim kâr | Net satış − tüm giderlerin net tutarı (gelir vergisi öncesi) |
| Ödenecek KDV | Satıştaki KDV − giderlerdeki KDV (negatifse devreden) |
| İade zararı | Gidiş kargo + dönüş kargo + ambalaj (net); ürün geri gelir, komisyon iade edilir |
| Beklenen kâr / sipariş | (1 − iade oranı) × birim kâr − iade oranı × iade zararı |
| Marj | Beklenen kâr ÷ net satış |
| E-ticaret stopajı | Net satış × %1 (vergiden mahsup edilir, kârı azaltmaz) |
| Hakediş | Satış fiyatı − komisyon − kargo − hizmet bedeli − stopaj |

## Oranları güncelleme

Komisyon oranları, hizmet bedeli ve kargo tablosu `data/marketplaces.json` dosyasındadır. Bu dosyadaki değerler **örnektir**; pazaryerleri oranları sık değiştirir, kendi satıcı panelinizdeki değerleri girin. Başka bir dosya kullanmak için:

```bash
PAZARYERI_DATA=/yol/benim-oranlarim.json uvicorn app.main:app
```

## Testler

```bash
pytest -q
```

Testler, yuvarlak sayılarla hazırlanmış `tests/data/test_marketplaces.json` dosyasını kullanır; böylece örnek oranlar değişse de testler bozulmaz.

## Proje yapısı

```
app/
├── main.py           # FastAPI uygulaması
├── models.py         # Pydantic şemaları
├── money.py          # Decimal ve KDV yardımcıları
├── marketplaces.py   # komisyon, hizmet bedeli, kargo tablosu
├── calculator.py     # birim kâr ve KDV dökümü
├── returns.py        # iade etkisi
├── payout.py         # e-ticaret stopajı, hakediş
├── report.py         # hepsini birleştiren rapor
├── pricing.py        # hedefe göre fiyat önerisi
├── csv_export.py
├── routes/           # API uçları
└── static/           # web arayüzü
```
