"""
KROK 2 — uruchomienie zapytań biznesowych SQL.

Dla każdego pliku sql/analizy/NN_nazwa.sql skrypt:
  * wykonuje zapytanie na bazie data/olist.db,
  * zapisuje wynik do wyniki/NN_nazwa.csv (z tych plików korzystają wykresy),
  * dopisuje tabelę z wynikiem do zbiorczego raportu wyniki/WYNIKI.md.

Uruchomienie (najpierw musi istnieć baza z kroku 1):
    python src/run_queries.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "olist.db"
QUERIES_DIR = ROOT / "sql" / "analizy"
RESULTS_DIR = ROOT / "wyniki"


def question_of(sql: str) -> str:
    """Wyciąga z komentarza '-- Pytanie: ...' treść pytania biznesowego.

    Pytanie może zajmować kilka linii – kolejne linie są wtedy wcięte ('--      ...').
    """
    parts: list[str] = []
    for line in sql.splitlines():
        if line.startswith("-- Pytanie:"):
            parts.append(line.removeprefix("-- Pytanie:").strip())
        elif parts and line.startswith("--   "):
            parts.append(line.removeprefix("--").strip())
        elif parts:
            break
    return " ".join(parts)


def to_markdown(df: pd.DataFrame) -> str:
    """Prosta tabela Markdown (bez dodatkowych bibliotek)."""
    def fmt(value) -> str:
        if pd.isna(value):
            return ""
        if isinstance(value, float) and value.is_integer():
            return f"{int(value)}"
        return str(value)

    header = "| " + " | ".join(df.columns) + " |"
    separator = "| " + " | ".join("---" for _ in df.columns) + " |"
    rows = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, separator, *rows])


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError("Brak bazy data/olist.db – najpierw uruchom src/clean_and_load.py")

    RESULTS_DIR.mkdir(exist_ok=True)
    report = [
        "# Wyniki zapytań SQL",
        "",
        "Plik generowany automatycznie przez `src/run_queries.py`. "
        "Treść zapytań: folder [`sql/analizy`](../sql/analizy).",
        "",
    ]

    con = sqlite3.connect(DB_PATH)
    try:
        for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
            sql = sql_file.read_text(encoding="utf-8")
            result = pd.read_sql_query(sql, con)
            result.to_csv(RESULTS_DIR / f"{sql_file.stem}.csv", index=False, encoding="utf-8")

            question = question_of(sql)
            print(f"\n=== {sql_file.name} ===\n{question}")
            print(result.to_string(index=False, max_rows=25))

            report += [
                f"## {sql_file.stem}",
                "",
                f"**{question}**",
                "",
                f"Zapytanie: [`{sql_file.name}`](../sql/analizy/{sql_file.name})",
                "",
                to_markdown(result),
                "",
            ]
    finally:
        con.close()

    (RESULTS_DIR / "WYNIKI.md").write_text("\n".join(report), encoding="utf-8")
    print(f"\nRaport zbiorczy: {(RESULTS_DIR / 'WYNIKI.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
