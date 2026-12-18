# Czy spóźniona dostawa psuje ocenę sklepu?

**Analiza ~100 tys. prawdziwych zamówień brazylijskiej platformy e-commerce Olist (2016–2018).**
Jedno pytanie biznesowe: *jak terminowość dostaw wpływa na oceny klientów i których
sprzedawców oraz regionów dotyczy to najbardziej?*

`Python (pandas)` · `SQL (SQLite)` · `Power BI` · 8 powiązanych tabel · 99 441 zamówień

---

## W skrócie

- **6,8% zamówień dociera po terminie**, ale to one odpowiadają za **32,5% wszystkich złych
  opinii** (1–2 gwiazdki).
- Średnia ocena spada z **4,29** (na czas) do **2,27** (po terminie). Działa to jak „dawka”:
  1–3 dni spóźnienia to ocena 3,29, a ponad tydzień – poniżej 1,7.
- **70% ocen spóźnionych zamówień klient wystawia, zanim paczka do niego dotrze** – ocenia
  więc nie produkt, tylko to, że paczki nie ma.
- Problem ma dwa źródła: **28% spóźnień zaczyna się u sprzedawcy** (nadał paczkę po terminie),
  **72% powstaje po nadaniu** – w transporcie albo przez zbyt krótko obiecany termin. Najgorzej
  jest na **północnym wschodzie Brazylii** (Alagoas 21%, Maranhão 17%) i w **Rio de Janeiro**
  (12%, ale aż 23% wszystkich spóźnionych paczek).

![Średnia ocena wg terminowości dostawy](wykresy/01_ocena_vs_terminowosc.png)

---

## Co bym zrobił na miejscu Olist

1. **Obiecywałbym termin dostawy osobno dla każdego regionu, tak żeby nigdzie nie spóźniało się
   więcej niż 5% paczek.**
   *Dlaczego:* w Amazonas czy Rondônii obiecuje się 39–47 dni i spóźnień jest ok. 3%,
   a na północnym wschodzie i w Rio de Janeiro po terminie przychodzi co 5.–8. paczka.
2. **Pilnowałbym terminu nadania u sprzedawców: alert po jego przekroczeniu, a przy
   powtarzających się opóźnieniach niższa pozycja w wynikach wyszukiwania.**
   *Dlaczego:* paczka nadana po terminie spóźnia się 4 razy częściej (20,9% vs 5,4%)
   i to od niej zaczyna się 28% wszystkich spóźnień.
3. **Uprzedzałbym klienta o spóźnieniu z nowym terminem, zanim sam się zorientuje, a ankietę
   wysyłał dopiero po doręczeniu.**
   *Dlaczego:* 70% ocen spóźnionych zamówień klient wystawia, zanim paczka do niego dotrze.
4. **Przed szczytami (Black Friday, luty–marzec) rezerwowałbym większe moce u przewoźników
   i wydłużał obiecany termin.**
   *Dlaczego:* w tych miesiącach odsetek spóźnień skakał z ok. 4–6% do 12–19%.

**O jaką stawkę chodzi:** gdyby spóźnione zamówienia oceniano tak jak te dostarczone na czas,
platforma miałaby **ok. 3,4 tys. (28%) mniej złych opinii**, a średnia ocena wzrosłaby
z **4,16 do 4,29**.

---

## Wyniki krok po kroku

Wszystkie liczby pochodzą z zapytań w folderze [`sql/analizy`](sql/analizy); pełne tabele
wyników są w [`wyniki/WYNIKI.md`](wyniki/WYNIKI.md).

### 1. Jaki procent zamówień dotarł po terminie?
[`02_odsetek_spoznien.sql`](sql/analizy/02_odsetek_spoznien.sql)

| Wskaźnik | Wartość |
|---|---|
| Zamówienia dostarczone | 96 470 |
| Spóźnione | 6 534 (**6,8%**) |
| Średni czas dostawy | 12,6 dnia |
| Średni obiecany czas | 24,4 dnia |
| Średnie spóźnienie (gdy już jest) | 10,6 dnia; 44% spóźnień trwa ponad tydzień |

Obiecany termin jest średnio dwa razy dłuższy niż faktyczna dostawa, a mimo to 6,8% paczek
się spóźnia – zapas jest więc rozłożony nierówno (patrz punkt 4).

### 2. Średnia ocena: na czas vs po terminie
[`03_ocena_a_terminowosc.sql`](sql/analizy/03_ocena_a_terminowosc.sql) ·
[`04_zle_opinie_przez_spoznienia.sql`](sql/analizy/04_zle_opinie_przez_spoznienia.sql)

| | Na czas | Po terminie |
|---|---|---|
| Średnia ocena | **4,29** | **2,27** |
| Oceny 1–2 gwiazdki | 9,3% | 62,4% |
| Oceny 5 gwiazdek | 62,3% | 16,5% |

- Spóźnione zamówienia to 6,7% ocenionych zamówień, ale **32,5% złych opinii**.
- **70,1%** ocen spóźnionych zamówień klient wystawił przed doręczeniem paczki.

### 3. Kiedy spóźnień jest najwięcej?
[`01_sprzedaz_i_terminowosc_miesiecznie.sql`](sql/analizy/01_sprzedaz_i_terminowosc_miesiecznie.sql)

![Sprzedaż i spóźnienia miesięcznie](wykresy/02_sprzedaz_i_spoznienia_miesiecznie.png)

- **Listopad 2017 (Black Friday):** sprzedaż +53% m/m, spóźnień 12,4%. Wtedy częściej
  zawodzili i sprzedawcy (12,9% nadań po terminie), i przewoźnicy.
- **Luty–marzec 2018:** spóźnień 14,1% i 19,0%, choć liczba zamówień była podobna jak
  w styczniu. W marcu sprzedawcy nadawali paczki normalnie (8,5% nadań po terminie),
  za to paczka jechała u przewoźnika średnio **13 dni zamiast 8–9**. To był problem transportu.

### 4. Które regiony najczęściej się spóźniają?
[`05_regiony.sql`](sql/analizy/05_regiony.sql)

![Spóźnienia wg stanów](wykresy/03_spoznienia_wg_stanow.png)

- Najwyższy odsetek spóźnień: **Alagoas 21,4%, Maranhão 17,4%, Sergipe 15,2%** – północny
  wschód kraju. Tam też oceny są najniższe (ok. 3,8–3,9).
- W liczbach bezwzględnych liczą się **São Paulo (27,9% wszystkich spóźnień) i Rio de Janeiro
  (22,9%)** – razem ponad połowa. W Rio spóźnia się co 8. paczka, w São Paulo co 22.
- W Amazonas, Rondônii i Amapá obiecuje się 39–47 dni i spóźnień jest tylko ~3%. To pokazuje,
  że kluczowe jest dobranie obiecanego terminu do trasy, a nie jeden zapas dla wszystkich.

### 5. Sprzedawca czy przewoźnik?
[`06_sprzedawca_czy_przewoznik.sql`](sql/analizy/06_sprzedawca_czy_przewoznik.sql) ·
[`07_sprzedawcy_ranking.sql`](sql/analizy/07_sprzedawcy_ranking.sql)

![Sprzedawca czy przewoźnik](wykresy/04_sprzedawca_czy_przewoznik.png)

- 9% zamówień sprzedawca nadał po wyznaczonym terminie. Takie paczki spóźniają się w 20,9%
  przypadków (vs 5,4%) i odpowiadają za **27,8% wszystkich spóźnień**.
- W rankingu sprzedawców (min. 50 zamówień) u najgorszych po terminie dociera 20–30% zamówień,
  a niektórzy nadają po czasie ponad połowę paczek – to gotowa lista do rozmowy z opiekunem
  sprzedawców.

### 6. Które kategorie mają najwięcej złych opinii?
[`08_kategorie_zle_opinie.sql`](sql/analizy/08_kategorie_zle_opinie.sql)

![Kategorie a złe opinie](wykresy/05_kategorie_zle_opinie.png)

- W każdej kategorii spóźnienia dokładają ok. 2–5 punktów procentowych złych opinii.
- **Meble biurowe** mają 21,9% złych opinii, a nawet przy dostawie na czas 18,5%. Tu problemem
  nie jest dostawa, tylko sam produkt (np. jakość lub montaż) – to osobny temat dla zespołu
  kategorii.

---

## Dashboard Power BI

Trzy strony: **Sprzedaż**, **Terminowość dostaw**, **Oceny klientów**. Instrukcja budowy krok
po kroku (model danych, miary DAX, układ stron, wartości kontrolne):
[`powerbi/INSTRUKCJA.md`](powerbi/INSTRUKCJA.md).

<!--
Po zbudowaniu dashboardu wstaw zrzuty do powerbi/zrzuty/ i usuń znaczniki komentarza:

![Strona 1 – Sprzedaż](powerbi/zrzuty/strona1_sprzedaz.png)
![Strona 2 – Terminowość dostaw](powerbi/zrzuty/strona2_terminowosc.png)
![Strona 3 – Oceny klientów](powerbi/zrzuty/strona3_oceny.png)
-->

---

## Jak to zrobiłem

```mermaid
flowchart LR
    A["9 plików CSV<br/>(Olist / Kaggle)"] --> B["Python + pandas<br/>czyszczenie"]
    B --> C[("SQLite<br/>olist.db")]
    C --> D["8 zapytań SQL"]
    D --> E["wyniki CSV<br/>+ wykresy"]
    C --> F["eksport tabel"] --> G["Power BI<br/>3 strony"]
```

1. **Python** – [`src/clean_and_load.py`](src/clean_and_load.py) wczytuje 9 plików CSV, czyści
   je i ładuje do bazy SQLite ze schematem z kluczami głównymi i obcymi
   ([`sql/schemat.sql`](sql/schemat.sql)). Każda poprawka trafia do
   [logu czyszczenia](wyniki/log_czyszczenia.csv), m.in.:
   - 551 zduplikowanych opinii (to samo zamówienie oceniane kilka razy → zostaje najnowsza),
   - 189 niemożliwych dat (paczka nadana przed zakupem albo doręczona przed nadaniem),
   - ~25 tys. kodów pocztowych, którym w pliku obcięto zero na początku,
   - 261 831 zduplikowanych punktów geolokalizacji, 610 produktów bez kategorii,
     brakujące tłumaczenia kategorii.
2. **SQL** – widok [`v_zamowienia`](sql/widok_zamowienia.sql) liczy raz wszystkie definicje
   (spóźnienie, dni po terminie, zła opinia), a 8 zapytań w [`sql/analizy`](sql/analizy)
   odpowiada na pytania biznesowe. Użyte techniki: JOIN-y do 4 tabel, CTE, agregacja
   warunkowa, `HAVING`, funkcje okna (`LAG`, `RANK`, `SUM() OVER ()`).
3. **Wykresy** – [`src/make_charts.py`](src/make_charts.py) rysuje je wyłącznie z wyników SQL.
4. **Power BI** – [`src/export_powerbi.py`](src/export_powerbi.py) przygotowuje model
   „gwiazdy” (2 tabele faktów + wymiary), a w [`powerbi/`](powerbi) są miary DAX i motyw.

Szczegóły tabel i definicji: [`docs/slownik_danych.md`](docs/slownik_danych.md).

### Najważniejsze definicje

- **Spóźnienie** – paczka doręczona późniejszego dnia niż obiecany termin (porównuję same
  daty, bo obiecany termin w danych nie ma godziny).
- **Zła opinia** – ocena 1 lub 2 gwiazdki.
- **Nadanie po terminie** – sprzedawca przekazał paczkę przewoźnikowi później niż termin
  `shipping_limit_date` wyznaczony przez platformę.

---

## Jak uruchomić

```bash
git clone https://github.com/SANIKOSEK/Czy-spozniona-dostawa-psuje-ocene-sklepu.git
cd Czy-spozniona-dostawa-psuje-ocene-sklepu
pip install -r requirements.txt
```

**Cały projekt jednym poleceniem:**

```bash
python run_all.py
```

Za pierwszym razem skrypt pobierze dane (9 plików CSV, ok. 120 MB) do `data/raw/`
z publicznego repozytorium firmy Olist
([olist/work-at-olist-data](https://github.com/olist/work-at-olist-data)). To te same pliki
co na [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), ale nie trzeba
zakładać konta. Kolejne uruchomienia trwają ok. 30 s.

Krok po kroku: `src/download_data.py` → `src/clean_and_load.py` → `src/run_queries.py`
→ `src/make_charts.py` → `src/export_powerbi.py`.

---

## Struktura repozytorium

```
├── run_all.py                  # uruchamia wszystkie kroki po kolei
├── src/
│   ├── download_data.py        # 0. pobranie danych → data/raw/
│   ├── clean_and_load.py       # 1. CSV → czyszczenie → SQLite
│   ├── run_queries.py          # 2. zapytania SQL → wyniki/
│   ├── make_charts.py          # 3. wykresy → wykresy/
│   └── export_powerbi.py       # 4. tabele dla Power BI → data/powerbi/
├── sql/
│   ├── schemat.sql             # tabele, klucze, indeksy
│   ├── widok_zamowienia.sql    # widok analityczny v_zamowienia
│   └── analizy/                # 8 zapytań biznesowych
├── wyniki/                     # wyniki zapytań (CSV + WYNIKI.md) i log czyszczenia
├── wykresy/                    # wykresy PNG użyte w README
├── powerbi/                    # instrukcja dashboardu, miary DAX, motyw, zrzuty
├── docs/                       # słownik danych, ściąga na rozmowę
└── data/
    ├── raw/                    # surowe CSV (pobiera je download_data.py)
    └── reference/              # słowniki: stany Brazylii, kategorie po polsku
```

---

## Ograniczenia

- To analiza **korelacji**, nie eksperyment. Za tym, że to spóźnienie obniża ocenę (a nie
  coś innego), przemawiają jednak: wyraźna zależność „im dłużej, tym gorzej” oraz to, że
  większość złych ocen powstaje, zanim paczka dotrze.
- Dane nie mówią, który przewoźnik wiózł paczkę, dlatego „po stronie transportu” oznacza
  wszystko po nadaniu: przewóz i zbyt krótko obiecany termin.
- Zamówienia z kilkoma sprzedawcami (1,3%) liczą się w rankingu każdemu z nich.
- Dane obejmują lata 2016–2018 i rynek brazylijski.

## Dane i licencja

Zbiór: *Brazilian E-Commerce Public Dataset by Olist*
([Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licencja
CC BY-NC-SA 4.0). Dane są zanonimizowane. Projekt ma charakter edukacyjny (portfolio).

## Autor

**Kacper Duży** · [LinkedIn](https://www.linkedin.com/in/kacper-du%C5%BCy-2414572a3/) · [kacperduzy2003@gmail.com](mailto:kacperduzy2003@gmail.com) ·
[GitHub](https://github.com/SANIKOSEK) · [portfolio](https://sanikosek.github.io)
