"""
KROK 0 — pobranie surowych danych Olist (9 plików CSV, ok. 120 MB) do data/raw.

Pliki pochodzą z publicznego repozytorium firmy Olist na GitHubie
(github.com/olist/work-at-olist-data). To te same pliki co na Kaggle,
ale nie trzeba zakładać konta. Pliki, które już są w data/raw, są pomijane.

Uruchomienie:
    python src/download_data.py
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
BASE_URL = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"

FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = RAW_DIR / name
        if target.exists() and target.stat().st_size > 0:
            print(f"Jest już: {name}")
            continue
        print(f"Pobieram: {name} ...", end=" ", flush=True)
        temp = target.with_suffix(".part")
        urllib.request.urlretrieve(BASE_URL + name, temp)
        temp.replace(target)  # dopiero pełny plik dostaje właściwą nazwę
        print(f"{target.stat().st_size / 1_000_000:.1f} MB")
    print("Dane są w folderze data/raw.")


if __name__ == "__main__":
    main()
