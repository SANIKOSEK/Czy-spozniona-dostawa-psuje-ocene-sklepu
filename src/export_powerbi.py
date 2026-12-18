"""
KROK 4 — eksport tabel do Power BI.

Power BI dostaje model w układzie "gwiazdy": dwie tabele faktów (zamówienia
i pozycje zamówień) oraz dwie tabele wymiarów (sprzedawcy, stany). Kalendarz
tworzymy już w Power BI formułą DAX (powerbi/INSTRUKCJA.md).

Pliki trafiają do data/powerbi/*.csv (UTF-8 z BOM – wtedy Power BI poprawnie
czyta polskie znaki). Liczby mają kropkę dziesiętną: przed importem ustaw
w Power BI ustawienia regionalne pliku na "Angielski (Stany Zjednoczone)".

Uruchomienie:
    python src/export_powerbi.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "olist.db"
OUT_DIR = ROOT / "data" / "powerbi"

QUERIES = {
    # Fakt 1: jedno zamówienie = jeden wiersz (prosto z widoku v_zamowienia)
    "zamowienia": """
        SELECT
            order_id,
            klient_id,
            stan_klienta,
            status,
            date(data_zakupu)                         AS data_zakupu,
            wartosc_produktow,
            koszt_dostawy,
            wartosc_zamowienia,
            liczba_pozycji,
            CASE WHEN status IN ('canceled', 'unavailable') THEN 0 ELSE 1 END AS czy_sprzedaz,
            czy_dostarczone,
            czy_spoznione,
            dni_po_terminie,
            przedzial_nr,
            przedzial_terminowosci,
            dni_dostawy,
            dni_obiecane,
            dni_u_sprzedawcy,
            dni_u_przewoznika,
            czy_nadanie_po_terminie,
            CASE czy_nadanie_po_terminie
                WHEN 1 THEN 'Sprzedawca nadał po terminie'
                WHEN 0 THEN 'Sprzedawca nadał w terminie'
                ELSE 'Brak danych o nadaniu'
            END                                       AS etap_nadania,
            ocena,
            czy_zla_opinia,
            czy_ocena_przed_doreczeniem
        FROM v_zamowienia
    """,
    # Fakt 2: jedna pozycja zamówienia = jeden wiersz. Kilka kolumn z poziomu
    # zamówienia (czy spóźnione, ocena) kopiujemy tutaj, żeby miary dla
    # sprzedawców i kategorii były proste i nie wymagały filtrów dwukierunkowych.
    "pozycje": """
        SELECT
            oi.order_id,
            oi.order_item_id,
            oi.product_id,
            oi.seller_id,
            k.category_pl                             AS kategoria,
            oi.price                                  AS cena,
            oi.freight_value                          AS koszt_dostawy,
            z.czy_sprzedaz,
            z.czy_dostarczone,
            z.czy_spoznione,
            z.ocena,
            z.czy_zla_opinia,
            -- nadanie po terminie liczone dla terminu TEGO sprzedawcy
            CASE WHEN z.data_nadania IS NULL THEN NULL
                 WHEN z.data_nadania > oi.shipping_limit_date THEN 1 ELSE 0 END
                                                      AS czy_nadanie_po_terminie
        FROM order_items oi
        JOIN products   p ON p.product_id = oi.product_id
        JOIN categories k ON k.product_category_name = p.product_category_name
        JOIN (
            SELECT order_id, data_nadania, czy_dostarczone, czy_spoznione, ocena, czy_zla_opinia,
                   CASE WHEN status IN ('canceled', 'unavailable') THEN 0 ELSE 1 END AS czy_sprzedaz
            FROM v_zamowienia
        ) z ON z.order_id = oi.order_id
    """,
    "sprzedawcy": """
        SELECT
            s.seller_id,
            substr(s.seller_id, 1, 8)                 AS sprzedawca,
            s.seller_city                             AS miasto,
            s.seller_state                            AS stan,
            st.region_pl                              AS region
        FROM sellers s
        JOIN states st ON st.state_code = s.seller_state
    """,
    "stany": """
        SELECT
            state_code                                AS stan,
            state_name                                AS nazwa_stanu,
            region_pl                                 AS region,
            lat,
            lng
        FROM states
    """,
}


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError("Brak bazy data/olist.db – najpierw uruchom src/clean_and_load.py")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(DB_PATH)
    try:
        for name, sql in QUERIES.items():
            df = pd.read_sql_query(sql, con)
            # Kolumny 0/1 i liczby całkowite z brakami zapisujemy jako liczby
            # całkowite (bez ".0"), żeby Power BI rozpoznał je jako liczby całkowite.
            for col in df.columns:
                if df[col].dtype == "float64" and df[col].dropna().mod(1).eq(0).all():
                    df[col] = df[col].astype("Int64")
            path = OUT_DIR / f"{name}.csv"
            df.to_csv(path, index=False, encoding="utf-8-sig")
            print(f"Zapisano {path.relative_to(ROOT)}: {len(df):,} wierszy, {len(df.columns)} kolumn")
    finally:
        con.close()


if __name__ == "__main__":
    main()
