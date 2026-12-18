# Dashboard Power BI – instrukcja krok po kroku

Dashboard ma 3 strony: **Sprzedaż**, **Terminowość dostaw**, **Oceny klientów**.
Budowa zajmuje ok. 2–3 godzin. Potrzebujesz Power BI Desktop (darmowy, Windows,
Microsoft Store).

Nazwy menu podaję po polsku, a w nawiasie po angielsku – zależnie od wersji językowej.

---

## 0. Przygotuj dane

W głównym folderze projektu uruchom (za pierwszym razem pobierze ok. 120 MB danych):

```bash
pip install -r requirements.txt
python run_all.py
```

W folderze `data/powerbi/` pojawią się 4 pliki CSV:

| Plik | Wiersze | Co zawiera |
|---|---|---|
| `zamowienia.csv` | 99 441 | 1 wiersz = 1 zamówienie: daty, czas dostawy, czy spóźnione, ocena |
| `pozycje.csv` | 112 650 | 1 wiersz = 1 produkt w zamówieniu: sprzedawca, kategoria, cena |
| `sprzedawcy.csv` | 3 095 | sprzedawca: miasto, stan, region |
| `stany.csv` | 27 | stan Brazylii: nazwa, region, współrzędne |

## 1. Import

1. **Najpierw** ustaw kropkę jako separator dziesiętny (w plikach jest `12.5`, a polski
   Windows czyta `12,5`):
   *Plik → Opcje i ustawienia → Opcje → BIEŻĄCY PLIK → Ustawienia regionalne →
   Ustawienia regionalne na potrzeby importu: **Angielski (Stany Zjednoczone)***
   (*File → Options and settings → Options → CURRENT FILE → Regional settings → English (United States)*).
2. *Narzędzia główne → Pobierz dane → Tekst/CSV* (*Home → Get data → Text/CSV*) – wczytaj
   po kolei 4 pliki. W oknie podglądu sprawdź, że polskie znaki wyglądają dobrze
   (pochodzenie pliku: *65001: Unicode (UTF-8)*), i kliknij **Załaduj**.
3. Sprawdź typy kolumn (widok tabeli, kliknij kolumnę → *Typ danych*):
   - `zamowienia[data_zakupu]` → **Data**,
   - `cena`, `wartosc_*`, `koszt_dostawy`, `dni_*`, `lat`, `lng` → **Liczba dziesiętna**,
   - kolumny `czy_*`, `ocena`, `przedzial_nr`, `liczba_pozycji` → **Liczba całkowita**.

## 2. Tabela kalendarza

*Modelowanie → Nowa tabela* (*Modeling → New table*) i wklej:

```DAX
Kalendarz =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2016, 9, 1 ), DATE ( 2018, 10, 31 ) ),
    "Rok", YEAR ( [Date] ),
    "Miesiąc nr", MONTH ( [Date] ),
    "Rok-miesiąc", FORMAT ( [Date], "yyyy-mm" ),
    "Rok-miesiąc nr", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
)
```

Potem: zaznacz tabelę → *Oznacz jako tabelę dat* (*Mark as date table*) → kolumna `Date`.
Kolumnę `Rok-miesiąc` posortuj według `Rok-miesiąc nr`
(*Narzędzia kolumn → Sortuj według kolumny*).

## 3. Relacje (widok modelu)

Przeciągnij pola, aby powstały 4 relacje **jeden-do-wielu, kierunek filtrowania: pojedynczy**:

```
Kalendarz[Date]        1 ──── *  zamowienia[data_zakupu]
stany[stan]            1 ──── *  zamowienia[stan_klienta]
zamowienia[order_id]   1 ──── *  pozycje[order_id]
sprzedawcy[seller_id]  1 ──── *  pozycje[seller_id]
```

To klasyczny model „gwiazdy”: filtry płyną od wymiarów (kalendarz, stany, sprzedawcy)
do faktów (zamówienia, pozycje). Fragmentator roku albo regionu filtruje więc
jednocześnie zamówienia i ich pozycje.

Dodatkowo: `zamowienia[przedzial_terminowosci]` → *Sortuj według kolumny* → `przedzial_nr`.

## 4. Miary i motyw

1. Utwórz pustą tabelę na miary: *Narzędzia główne → Wprowadź dane* → nazwa `_Miary` → *Załaduj*.
2. Dodaj miary. **Najszybciej wszystkie naraz:** kliknij po lewej ikonę widoku zapytań DAX
   (*DAX query view*), wklej cały plik [`miary_naraz.dax`](miary_naraz.dax) i kliknij **Run**.
   Na dole pojawi się wiersz z wartościami kontrolnymi (porównaj z krokiem 6). Potem kliknij
   szary napis **Update model: Add new measure** nad każdą z 28 miar – każde kliknięcie dodaje
   jedną miarę do tabeli `_Miary`. (Przycisk *Update model with changes* obok *Run* liczy tylko
   zmiany w miarach, które już są w modelu, więc przy nowych miarach pokazuje 0.)
   Wolniejsza droga: *Nowa miara* i wklejanie miar z [`miary.dax`](miary.dax) po jednej.
3. Ustaw formaty (zaznacz miarę → *Measure tools*):
   - **Procent, 1 miejsce po przecinku:** wszystkie miary zaczynające się od `%` oraz
     `Udział spóźnień w złych opiniach` i `Udział spóźnień z nadaniem po terminie`,
   - **Liczba dziesiętna, 2 miejsca:** wszystkie miary ze słowem „ocena” i `Różnica ocen`,
   - **Liczba dziesiętna, 1 miejsce:** miary z „(dni)”,
   - **Liczba całkowita z separatorem tysięcy:** liczby zamówień, klientów, ocen i sprzedaż (BRL).
4. Motyw: *Widok → Motywy → Przeglądaj motywy* (*View → Themes → Browse for themes*) →
   [`motyw_olist.json`](motyw_olist.json). Niebieski = na czas, czerwony = spóźnienie.

## 5. Strony raportu

Na każdej stronie u góry: tytuł strony (pole tekstowe) i dwa fragmentatory –
`Kalendarz[Rok]` oraz `stany[region]`. Zsynchronizuj je między stronami
(*Widok → Synchronizuj fragmentatory*).

### Strona 1 – Sprzedaż

```
┌───────────────────────────────────────────────────────────────────┐
│ Sprzedaż platformy Olist 2016–2018        [Rok ▾]  [Region ▾]     │
├───────────────┬───────────────┬────────────────┬──────────────────┤
│ Sprzedaż (BRL)│ Liczba zamówień│ Śr. wartość zam.│ Liczba klientów  │
├───────────────┴───────────────┴────────────────┴──────────────────┤
│ Wykres kolumnowy: Sprzedaż (BRL) wg Kalendarz[Rok-miesiąc]        │
├─────────────────────────────────┬─────────────────────────────────┤
│ Słupkowy: TOP 10 kategorii       │ Słupkowy: Sprzedaż wg stanu     │
│ (pozycje[kategoria],             │ (stany[nazwa_stanu])            │
│  Sprzedaż produktów (BRL))       │                                 │
└─────────────────────────────────┴─────────────────────────────────┘
```

| Wizualizacja | Pola |
|---|---|
| 4 × **Karta** | `Sprzedaż (BRL)`, `Liczba zamówień`, `Średnia wartość zamówienia (BRL)`, `Liczba klientów` |
| **Wykres kolumnowy grupowany** | Oś X: `Kalendarz[Rok-miesiąc]`, Oś Y: `Sprzedaż (BRL)` |
| **Wykres słupkowy** | Oś Y: `pozycje[kategoria]`, Oś X: `Sprzedaż produktów (BRL)`; filtr wizualizacji: *Pierwsze N = 10* wg `Sprzedaż produktów (BRL)` |
| **Wykres słupkowy** (albo *Mapa wypełniona*) | `stany[nazwa_stanu]`, `Sprzedaż (BRL)` |

### Strona 2 – Terminowość dostaw

```
┌───────────────────────────────────────────────────────────────────┐
│ Terminowość dostaw                         [Rok ▾]  [Region ▾]    │
├──────────────┬──────────────────┬──────────────────┬──────────────┤
│ % spóźnionych│ Śr. czas dostawy │ Śr. obiecany czas │ Śr. spóźnienie│
├──────────────┴──────────────────┴──────────────────┴──────────────┤
│ Liniowy: % spóźnionych wg Kalendarz[Rok-miesiąc] + linia średniej │
├─────────────────────────────────┬─────────────────────────────────┤
│ Słupkowy: % spóźnionych wg stanu │ Pierścieniowy: spóźnione wg      │
│ (posortowany malejąco)           │ etap_nadania                    │
├─────────────────────────────────┴─────────────────────────────────┤
│ Tabela: sprzedawcy z min. 50 zamówieniami, sort. wg % spóźnionych │
└───────────────────────────────────────────────────────────────────┘
```

| Wizualizacja | Pola |
|---|---|
| 4 × **Karta** | `% spóźnionych`, `Średni czas dostawy (dni)`, `Średni obiecany czas (dni)`, `Średnie spóźnienie (dni)` |
| **Wykres liniowy** | Oś X: `Kalendarz[Rok-miesiąc]`, Oś Y: `% spóźnionych`; w panelu *Analiza* dodaj *Linię średniej* |
| **Wykres słupkowy** | Oś Y: `stany[nazwa_stanu]`, Oś X: `% spóźnionych`; sortuj malejąco; *Formatowanie warunkowe* kolorów słupków: skala od niebieskiego do czerwonego |
| **Wykres pierścieniowy** | Legenda: `zamowienia[etap_nadania]`, Wartości: `Zamówienia spóźnione` (odfiltruj „Brak danych o nadaniu”) |
| **Tabela** | `sprzedawcy[sprzedawca]`, `sprzedawcy[stan]`, `Zamówienia dostarczone (pozycje)`, `% spóźnionych (pozycje)`, `% nadań po terminie (pozycje)`, `Średnia ocena (pozycje)`; filtr wizualizacji: `Zamówienia dostarczone (pozycje)` ≥ 50; sortuj wg `% spóźnionych (pozycje)` malejąco |

### Strona 3 – Oceny klientów

```
┌───────────────────────────────────────────────────────────────────┐
│ Czy spóźnienie psuje ocenę?                [Rok ▾]  [Region ▾]    │
├──────────────┬──────────────────┬──────────────────┬──────────────┤
│ Średnia ocena│ Ocena – na czas  │ Ocena – po terminie│ Udział spóźn.│
│              │                  │                   │ w złych opin.│
├──────────────┴──────────────────┴──────────────────┴──────────────┤
│ Kolumnowy: Średnia ocena wg przedzial_terminowosci (8 przedziałów)│
├─────────────────────────────────┬─────────────────────────────────┤
│ Słupkowy: % złych opinii wg      │ Punktowy: stany – % spóźnionych │
│ kategorii (ogółem vs na czas)    │ vs średnia ocena                │
├─────────────────────────────────┴─────────────────────────────────┤
│ Pole tekstowe: najważniejszy wniosek (1–2 zdania)                 │
└───────────────────────────────────────────────────────────────────┘
```

| Wizualizacja | Pola |
|---|---|
| 4 × **Karta** | `Średnia ocena`, `Średnia ocena – na czas`, `Średnia ocena – po terminie`, `Udział spóźnień w złych opiniach` |
| **Wykres kolumnowy** | Oś X: `zamowienia[przedzial_terminowosci]` (posortowane wg `przedzial_nr` – w menu „…” wybierz *Sortuj oś → przedzial_terminowosci → rosnąco*), Oś Y: `Średnia ocena`; kolory kolumn: *Kolumny → Kolor → fx*, styl *Reguły*, pole `przedzial_nr` (Minimum): 1–3 niebieski, 4 szary, 5–8 czerwony |
| **Wykres słupkowy grupowany** | Oś Y: `pozycje[kategoria]`, Oś X: `% złych opinii (pozycje)` i `% złych opinii – tylko na czas (pozycje)`; filtr wizualizacji: `Ocenione zamówienia (pozycje)` ≥ 1000; *Pierwsze N = 12* wg `% złych opinii (pozycje)` |
| **Wykres punktowy** | Wartości: `stany[stan]`, Oś X: `% spóźnionych`, Oś Y: `Średnia ocena`, Rozmiar: `Zamówienia dostarczone` |
| **Pole tekstowe** | np. „Spóźnione zamówienia to 7% dostaw, ale aż 32% złych opinii. 70% z nich klient wystawił, zanim paczka dotarła.” |

## 6. Sprawdź, czy liczby się zgadzają

Bez żadnych filtrów (wszystkie lata, wszystkie regiony) karty powinny pokazać
te same wartości co zapytania SQL (`wyniki/WYNIKI.md`):

| Miara | Oczekiwana wartość |
|---|---|
| Sprzedaż (BRL) | ok. 15,74 mln |
| Liczba zamówień | 98 207 |
| Średnia wartość zamówienia (BRL) | 160,28 |
| Zamówienia dostarczone | 96 470 |
| % spóźnionych | 6,8% |
| Średni czas dostawy (dni) | 12,6 |
| Średni obiecany czas (dni) | 24,4 |
| Średnie spóźnienie (dni) | 10,6 |
| Średnia ocena | 4,16 |
| Średnia ocena – na czas / po terminie | 4,29 / 2,27 |
| Udział spóźnień w złych opiniach | 32,5% |
| Udział spóźnień z nadaniem po terminie | 27,8% |
| % ocen przed doręczeniem (spóźnione) | 70,1% |

Jeśli coś się nie zgadza, najczęstsze przyczyny to: zły separator dziesiętny
(krok 1.1), brak relacji (krok 3) albo kolumna `data_zakupu` zapisana jako tekst.

## 7. Zrzuty ekranu do repozytorium

Zapisz każdą stronę jako PNG (np. *Wycinek* w Windows, `Win + Shift + S`) do folderu
[`zrzuty/`](zrzuty/) pod nazwami:

- `zrzuty/strona1_sprzedaz.png`
- `zrzuty/strona2_terminowosc.png`
- `zrzuty/strona3_oceny.png`

README projektu ma już przygotowane miejsca na te obrazki. Plik `.pbix` też możesz
dodać do folderu `powerbi/` (ma ok. 15–25 MB – GitHub przyjmuje pliki do 100 MB).
