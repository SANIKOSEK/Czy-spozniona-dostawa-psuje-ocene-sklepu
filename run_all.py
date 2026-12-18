"""
Uruchamia cały projekt od surowych CSV do wyników, wykresów i plików dla Power BI.

    python run_all.py

Kolejne kroki można też uruchamiać osobno (patrz README).
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    "src/download_data.py",    # 0. pobranie danych Olist -> data/raw (pomija pliki, które już są)
    "src/clean_and_load.py",   # 1. CSV -> czyszczenie -> SQLite
    "src/run_queries.py",      # 2. zapytania SQL -> wyniki/*.csv, wyniki/WYNIKI.md
    "src/make_charts.py",      # 3. wykresy -> wykresy/*.png
    "src/export_powerbi.py",   # 4. tabele dla Power BI -> data/powerbi/*.csv
]

for step in STEPS:
    print(f"\n######## {step} ########")
    subprocess.run([sys.executable, str(ROOT / step)], check=True)

print("\nGotowe.")
