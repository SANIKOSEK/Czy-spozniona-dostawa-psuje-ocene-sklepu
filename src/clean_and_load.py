"""
KROK 1 — wczytanie, czyszczenie i załadowanie danych Olist do bazy SQLite.

Co robi ten skrypt:
  1. wczytuje 9 plików CSV z folderu data/raw,
  2. czyści każdą tabelę: typy dat, duplikaty, braki, nielogiczne wartości,
  3. każdą poprawkę zapisuje w logu (wyniki/log_czyszczenia.csv), żeby było
     widać, CO zmieniliśmy, w ILU wierszach i DLACZEGO,
  4. tworzy bazę data/olist.db według schematu z kluczami (sql/schemat.sql),
  5. tworzy widok analityczny v_zamowienia (sql/widok_zamowienia.sql).

Uruchomienie (z głównego folderu projektu):
    python src/clean_and_load.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

# --- Ścieżki ----------------------------------------------------------------
# Path(__file__) to ten plik; parents[1] to folder projektu. Dzięki temu skrypt
# działa niezależnie od tego, z jakiego folderu go uruchomisz.
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REF_DIR = ROOT / "data" / "reference"
DB_PATH = ROOT / "data" / "olist.db"
SQL_DIR = ROOT / "sql"
LOG_PATH = ROOT / "wyniki" / "log_czyszczenia.csv"

RAW_FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Kody pocztowe muszą być tekstem: "01037" wczytane jako liczba straciłoby zero.
ZIP_COLUMNS = {
    "customer_zip_code_prefix": str,
    "seller_zip_code_prefix": str,
    "geolocation_zip_code_prefix": str,
}

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Prostokąt obejmujący Brazylię (z małym zapasem). Punkty spoza niego to błędy.
BRAZIL_LAT = (-33.75, 5.30)
BRAZIL_LNG = (-73.99, -34.79)


# --- Log czyszczenia ----------------------------------------------------------
cleaning_log: list[dict] = []


def log(table: str, issue: str, rows: int, decision: str) -> None:
    """Zapisuje jedną poprawkę do logu i wypisuje ją na ekran."""
    cleaning_log.append(
        {"tabela": table, "problem": issue, "liczba_wierszy": int(rows), "decyzja": decision}
    )
    print(f"  [{table}] {issue}: {rows} -> {decision}")


# --- Funkcje pomocnicze -------------------------------------------------------
def load_raw() -> dict[str, pd.DataFrame]:
    """Wczytuje wszystkie pliki CSV do słownika {nazwa_tabeli: DataFrame}."""
    frames = {}
    for name, file_name in RAW_FILES.items():
        path = RAW_DIR / file_name
        if not path.exists():
            raise FileNotFoundError(
                f"Brak pliku {path}. Uruchom najpierw: python src/download_data.py "
                f"(albo cały projekt: python run_all.py)."
            )
        frames[name] = pd.read_csv(path, dtype=ZIP_COLUMNS)
        print(f"Wczytano {file_name}: {len(frames[name]):,} wierszy")
    return frames


def parse_dates(df: pd.DataFrame, columns: list[str], table: str) -> pd.DataFrame:
    """Zamienia tekst na daty. Wartości w złym formacie stają się brakiem (NaT)."""
    for col in columns:
        before_missing = df[col].isna().sum()
        df[col] = pd.to_datetime(df[col], format=DATE_FORMAT, errors="coerce")
        broken = df[col].isna().sum() - before_missing
        if broken:
            log(table, f"zły format daty w {col}", broken, "zamienione na brak (NULL)")
    return df


def drop_full_duplicates(df: pd.DataFrame, table: str) -> pd.DataFrame:
    """Usuwa wiersze, które są w 100% identyczne."""
    dup = df.duplicated().sum()
    if dup:
        log(table, "identyczne zduplikowane wiersze", dup, "usunięte")
        df = df.drop_duplicates()
    return df


def clean_zip(series: pd.Series) -> pd.Series:
    """Kod pocztowy jako 5-cyfrowy tekst: '9790' -> '09790'."""
    return series.astype(str).str.strip().str.zfill(5)


def clean_text(series: pd.Series) -> pd.Series:
    """Usuwa spacje z początku/końca; pusty tekst zamienia na brak."""
    s = series.astype("string").str.strip()
    return s.mask(s == "")


def assert_unique(df: pd.DataFrame, key: list[str], table: str) -> None:
    """Sprawdza, czy klucz główny jest unikalny — inaczej baza by go odrzuciła."""
    dup = df.duplicated(subset=key).sum()
    if dup:
        raise ValueError(f"[{table}] klucz {key} nie jest unikalny ({dup} duplikatów)")


def drop_orphans(df: pd.DataFrame, column: str, valid: pd.Series, table: str, parent: str) -> pd.DataFrame:
    """Usuwa wiersze wskazujące na nieistniejący rekord w innej tabeli (klucz obcy)."""
    orphan = ~df[column].isin(valid)
    if orphan.any():
        log(table, f"{column} nie istnieje w tabeli {parent}", orphan.sum(), "usunięte")
        df = df[~orphan]
    return df


# --- Czyszczenie poszczególnych tabel ------------------------------------------
def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    table = "orders"
    df = drop_full_duplicates(df, table)
    df["order_status"] = df["order_status"].str.strip().str.lower()

    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    df = parse_dates(df, date_cols, table)

    # 1) Przekazanie przewoźnikowi PRZED zakupem — fizycznie niemożliwe.
    bad = df["order_delivered_carrier_date"] < df["order_purchase_timestamp"]
    log(table, "data nadania wcześniejsza niż data zakupu", bad.sum(),
        "data nadania zamieniona na brak (NULL)")
    df.loc[bad, "order_delivered_carrier_date"] = pd.NaT

    # 2) Doręczenie klientowi PRZED przekazaniem przewoźnikowi — też niemożliwe.
    #    Nie wiemy, która data jest błędna. Datę doręczenia zostawiamy, bo jest
    #    kluczowa dla analizy terminowości; usuwamy wątpliwą datę nadania.
    bad = df["order_delivered_customer_date"] < df["order_delivered_carrier_date"]
    log(table, "data doręczenia wcześniejsza niż data nadania", bad.sum(),
        "data nadania zamieniona na brak (NULL)")
    df.loc[bad, "order_delivered_carrier_date"] = pd.NaT

    # 3) Status 'delivered', ale brak daty doręczenia — nie da się ocenić terminowości.
    bad = (df["order_status"] == "delivered") & df["order_delivered_customer_date"].isna()
    log(table, "status 'delivered' bez daty doręczenia", bad.sum(),
        "pozostawione; widok v_zamowienia nie liczy ich jako dostarczonych")

    # 4) Zamówienie anulowane, a mimo to z datą doręczenia — sprzeczne dane.
    bad = (df["order_status"] == "canceled") & df["order_delivered_customer_date"].notna()
    log(table, "status 'canceled' z datą doręczenia", bad.sum(),
        "pozostawione; status ma pierwszeństwo, nie liczymy ich jako dostarczonych")

    assert_unique(df, ["order_id"], table)
    return df


def clean_reviews(df: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    table = "order_reviews"
    df = drop_full_duplicates(df, table)
    df = parse_dates(df, ["review_creation_date", "review_answer_timestamp"], table)
    df = drop_orphans(df, "order_id", orders["order_id"], table, "orders")

    bad = ~df["review_score"].between(1, 5)
    if bad.any():
        log(table, "ocena spoza zakresu 1-5", bad.sum(), "usunięte")
        df = df[~bad]

    # Ten sam review_id bywa przypięty do kilku zamówień (jedna ankieta dla
    # kilku zamówień klienta) — to nie błąd, tylko informacja.
    shared = df["review_id"].duplicated().sum()
    log(table, "review_id wspólny dla kilku zamówień", shared,
        "pozostawione; kluczem tabeli jest order_id, nie review_id")

    # Niektóre zamówienia mają kilka opinii (klient odpowiedział ponownie).
    # Zostawiamy NAJNOWSZĄ odpowiedź — to ostatnie zdanie klienta.
    df = df.sort_values("review_answer_timestamp")
    dup = df["order_id"].duplicated(keep="last")
    log(table, "kilka opinii do jednego zamówienia", dup.sum(),
        "zostawiona najnowsza opinia, starsze usunięte")
    df = df[~dup]

    for col in ["review_comment_title", "review_comment_message"]:
        df[col] = clean_text(df[col])

    assert_unique(df, ["order_id"], table)
    return df


def clean_items(df: pd.DataFrame, orders, products, sellers) -> pd.DataFrame:
    table = "order_items"
    df = drop_full_duplicates(df, table)
    df = parse_dates(df, ["shipping_limit_date"], table)
    df = drop_orphans(df, "order_id", orders["order_id"], table, "orders")
    df = drop_orphans(df, "product_id", products["product_id"], table, "products")
    df = drop_orphans(df, "seller_id", sellers["seller_id"], table, "sellers")

    bad = df["price"] <= 0
    if bad.any():
        log(table, "cena <= 0", bad.sum(), "usunięte")
        df = df[~bad]

    assert_unique(df, ["order_id", "order_item_id"], table)
    return df


def clean_payments(df: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    table = "order_payments"
    df = drop_full_duplicates(df, table)
    df = drop_orphans(df, "order_id", orders["order_id"], table, "orders")
    df["payment_type"] = df["payment_type"].str.strip().str.lower()

    bad = df["payment_installments"] < 1
    log(table, "liczba rat = 0", bad.sum(), "ustawione na 1 (płatność ma co najmniej 1 ratę)")
    df.loc[bad, "payment_installments"] = 1

    log(table, "typ płatności 'not_defined'", (df["payment_type"] == "not_defined").sum(),
        "pozostawione; nie wpływa na analizę dostaw")

    assert_unique(df, ["order_id", "payment_sequential"], table)
    return df


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    table = "customers"
    df = drop_full_duplicates(df, table)
    lost_zero = (df["customer_zip_code_prefix"].str.len() < 5).sum()
    log(table, "kod pocztowy bez zera wiodącego", lost_zero, "uzupełnione do 5 cyfr")
    df["customer_zip_code_prefix"] = clean_zip(df["customer_zip_code_prefix"])
    # małe litery + pojedyncze spacje ("sao  paulo" -> "sao paulo")
    df["customer_city"] = df["customer_city"].str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
    df["customer_state"] = df["customer_state"].str.strip().str.upper()
    assert_unique(df, ["customer_id"], table)
    return df


def clean_sellers(df: pd.DataFrame) -> pd.DataFrame:
    table = "sellers"
    df = drop_full_duplicates(df, table)
    lost_zero = (df["seller_zip_code_prefix"].str.len() < 5).sum()
    log(table, "kod pocztowy bez zera wiodącego", lost_zero, "uzupełnione do 5 cyfr")
    df["seller_zip_code_prefix"] = clean_zip(df["seller_zip_code_prefix"])
    # małe litery + pojedyncze spacje ("sao  paulo" -> "sao paulo")
    df["seller_city"] = df["seller_city"].str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
    df["seller_state"] = df["seller_state"].str.strip().str.upper()
    assert_unique(df, ["seller_id"], table)
    return df


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    table = "products"
    df = drop_full_duplicates(df, table)

    # W oryginale nazwy kolumn mają literówkę "lenght".
    df = df.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length",
    })
    log(table, "literówka w nazwach kolumn (lenght)", 2, "zmienione na 'length'")

    missing = df["product_category_name"].isna()
    log(table, "brak kategorii produktu", missing.sum(), "przypisana kategoria 'sem_categoria' (Brak kategorii)")
    df["product_category_name"] = df["product_category_name"].fillna("sem_categoria").str.strip()

    zero_weight = df["product_weight_g"] == 0
    log(table, "waga produktu = 0 g", zero_weight.sum(), "zamienione na brak (nierealna wartość)")
    df.loc[zero_weight, "product_weight_g"] = pd.NA

    assert_unique(df, ["product_id"], table)
    return df


def build_categories(translation: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Słownik kategorii: nazwa PT -> EN -> PL (PL z pliku data/reference/kategorie_pl.csv)."""
    table = "categories"
    ref = pd.read_csv(REF_DIR / "kategorie_pl.csv")

    missing = sorted(set(products["product_category_name"]) - set(translation["product_category_name"]) - {"sem_categoria"})
    log(table, f"kategorie bez tłumaczenia w pliku Olist ({', '.join(missing)})", len(missing),
        "tłumaczenie dodane z pliku kategorie_pl.csv")

    cats = ref.rename(columns={"product_category_name_english": "category_en",
                               "kategoria_pl": "category_pl"})
    # Literówki w angielskich nazwach z pliku Olist (np. 'costruction', 'fashio_').
    fixes = {"costruction": "construction", "fashio_": "fashion_", "confort": "comfort"}
    typo = cats["category_en"].str.contains("|".join(fixes))
    for wrong, right in fixes.items():
        cats["category_en"] = cats["category_en"].str.replace(wrong, right, regex=False)
    log(table, "literówki w angielskich nazwach kategorii", typo.sum(), "poprawione")

    not_covered = set(products["product_category_name"]) - set(cats["product_category_name"])
    if not_covered:
        raise ValueError(f"Kategorie bez tłumaczenia: {not_covered}")
    assert_unique(cats, ["product_category_name"], table)
    return cats[["product_category_name", "category_en", "category_pl"]]


def clean_geolocation(df: pd.DataFrame) -> pd.DataFrame:
    """Z ~1 mln punktów robimy jeden wiersz na kod pocztowy (środek = mediana)."""
    table = "geolocation"
    df = drop_full_duplicates(df, table)
    df["geolocation_zip_code_prefix"] = clean_zip(df["geolocation_zip_code_prefix"])

    outside = ~(df["geolocation_lat"].between(*BRAZIL_LAT) & df["geolocation_lng"].between(*BRAZIL_LNG))
    log(table, "współrzędne poza Brazylią", outside.sum(), "usunięte")
    df = df[~outside]

    before = len(df)
    geo = (
        df.groupby("geolocation_zip_code_prefix")
        .agg(
            lat=("geolocation_lat", "median"),
            lng=("geolocation_lng", "median"),
            # najczęściej występujące miasto/stan dla danego kodu
            city=("geolocation_city", lambda s: s.mode().iat[0]),
            state=("geolocation_state", lambda s: s.mode().iat[0]),
            n_points=("geolocation_lat", "size"),
        )
        .reset_index()
        .rename(columns={"geolocation_zip_code_prefix": "zip_code_prefix"})
    )
    log(table, "wiele punktów dla jednego kodu pocztowego", before - len(geo),
        "zagregowane do 1 wiersza na kod (mediana współrzędnych)")
    return geo


def build_states(geo: pd.DataFrame) -> pd.DataFrame:
    """Słownik stanów + środek każdego stanu policzony z danych geolokalizacyjnych."""
    states = pd.read_csv(REF_DIR / "stany.csv")
    centers = geo.groupby("state")[["lat", "lng"]].mean().round(4)
    states = states.merge(centers, left_on="state_code", right_index=True, how="left")
    assert_unique(states, ["state_code"], "states")
    return states


# --- Zapis do bazy ---------------------------------------------------------------
def to_sql_ready(df: pd.DataFrame) -> pd.DataFrame:
    """Daty -> tekst 'RRRR-MM-DD GG:MM:SS' (format SQLite); braki -> NULL."""
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime(DATE_FORMAT)
    return out.astype(object).where(out.notna(), None)


def write_database(tables: dict[str, pd.DataFrame]) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()  # budujemy bazę od zera, żeby wynik był powtarzalny

    con = sqlite3.connect(DB_PATH)
    try:
        con.executescript((SQL_DIR / "schemat.sql").read_text(encoding="utf-8"))
        con.execute("PRAGMA foreign_keys = ON;")
        # Kolejność ma znaczenie: najpierw tabele, na które wskazują klucze obce.
        for name, df in tables.items():
            df = to_sql_ready(df)
            placeholders = ", ".join("?" for _ in df.columns)
            columns = ", ".join(df.columns)
            con.executemany(
                f"INSERT INTO {name} ({columns}) VALUES ({placeholders})",
                df.itertuples(index=False, name=None),
            )
            print(f"Zapisano do bazy: {name:<15} {len(df):>9,} wierszy")
        con.executescript((SQL_DIR / "widok_zamowienia.sql").read_text(encoding="utf-8"))
        con.commit()

        problems = con.execute("PRAGMA foreign_key_check;").fetchall()
        if problems:
            raise ValueError(f"Naruszone klucze obce: {problems[:5]}")
        n = con.execute("SELECT COUNT(*) FROM v_zamowienia").fetchone()[0]
        print(f"Widok v_zamowienia: {n:,} zamówień")
    finally:
        con.close()


def main() -> None:
    print("== Wczytywanie plików CSV ==")
    raw = load_raw()

    print("\n== Czyszczenie ==")
    orders = clean_orders(raw["orders"])
    customers = clean_customers(raw["customers"])
    sellers = clean_sellers(raw["sellers"])
    products = clean_products(raw["products"])
    categories = build_categories(raw["category_translation"], products)
    reviews = clean_reviews(raw["order_reviews"], orders)
    items = clean_items(raw["order_items"], orders, products, sellers)
    payments = clean_payments(raw["order_payments"], orders)
    geolocation = clean_geolocation(raw["geolocation"])
    states = build_states(geolocation)

    print("\n== Zapis do SQLite ==")
    write_database({
        "states": states,
        "categories": categories,
        "customers": customers,
        "sellers": sellers,
        "products": products,
        "geolocation": geolocation,
        "orders": orders,
        "order_items": items,
        "order_payments": payments,
        "order_reviews": reviews,
    })

    LOG_PATH.parent.mkdir(exist_ok=True)
    pd.DataFrame(cleaning_log).to_csv(LOG_PATH, index=False, encoding="utf-8")
    print(f"\nLog czyszczenia: {LOG_PATH.relative_to(ROOT)}")
    print(f"Baza danych:     {DB_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
