# Jak opowiedzieć o tym projekcie na rozmowie

Ściąga do przygotowania się przed rozmową. Najpierw krótka wersja, potem omówienie kodu
krok po kroku i pytania, które mogą paść.

---

## 1. Wersja na 60 sekund

> „Wziąłem publiczne dane brazylijskiej platformy e-commerce Olist – około 100 tysięcy
> prawdziwych zamówień w 8 tabelach – i postawiłem jedno pytanie: czy spóźniona dostawa
> psuje ocenę sklepu i gdzie problem jest największy.
> W Pythonie wyczyściłem dane i załadowałem je do bazy SQLite, w SQL-u napisałem
> 8 zapytań, a wyniki pokazałem w dashboardzie Power BI.
> Wyszło, że tylko 6,8% zamówień się spóźnia, ale to one dają jedną trzecią wszystkich złych
> opinii – średnia ocena spada z 4,3 do 2,3. Co ciekawe, 70% tych ocen klient wystawia,
> zanim paczka w ogóle dotrze. Około 28% spóźnień zaczyna się u sprzedawcy, reszta
> w transporcie, a najgorzej jest na północnym wschodzie Brazylii i w Rio.
> Rekomendowałem m.in. obiecywanie terminu osobno dla każdego regionu i pilnowanie
> terminu nadania u sprzedawców.”

Pamiętaj o trzech liczbach: **6,8%** spóźnień · **4,29 vs 2,27** średniej oceny ·
**32,5%** złych opinii pochodzi ze spóźnień.

---

## 2. Projekt krok po kroku – co zrobiłem i dlaczego

### Krok 1. Czyszczenie danych w Pythonie (`src/clean_and_load.py`)

**Co robi:** wczytuje 9 plików CSV, poprawia błędy, zapisuje wszystko do bazy SQLite
i prowadzi log poprawek.

Fragmenty warte omówienia:

```python
ZIP_COLUMNS = {"customer_zip_code_prefix": str, ...}
frames[name] = pd.read_csv(path, dtype=ZIP_COLUMNS)
...
series.astype(str).str.strip().str.zfill(5)
```
Kod pocztowy to **etykieta, nie liczba**. Gdyby wczytać go jako liczbę, `01037` stałby się
`1037`. W pliku klientów zera już były obcięte (24 tys. wierszy), więc uzupełniam je
`zfill(5)`, żeby kody pasowały do tabeli geolokalizacji.

```python
df = df.sort_values("review_answer_timestamp")
dup = df["order_id"].duplicated(keep="last")
df = df[~dup]
```
Niektóre zamówienia mają kilka opinii. Sortuję po dacie odpowiedzi i zostawiam **ostatnią**
(`keep="last"`) – to końcowe zdanie klienta. Bez tego część zamówień liczyłaby się podwójnie
w średnich.

```python
bad = df["order_delivered_carrier_date"] < df["order_purchase_timestamp"]
df.loc[bad, "order_delivered_carrier_date"] = pd.NaT
```
Paczka nie może zostać nadana przed zakupem. Nie usuwam całego zamówienia (reszta danych
jest dobra) – usuwam tylko błędną datę. **Każdą taką decyzję zapisuję w logu**
(`wyniki/log_czyszczenia.csv`), żeby było widać, co zmieniłem i w ilu wierszach.

```python
con.executescript((SQL_DIR / "schemat.sql").read_text(encoding="utf-8"))
...
problems = con.execute("PRAGMA foreign_key_check;").fetchall()
```
Bazę tworzę według własnego schematu z **kluczami głównymi i obcymi**, a na końcu sprawdzam,
czy żadna pozycja nie wskazuje na nieistniejący produkt albo zamówienie. To kontrola
jakości: jeśli coś się nie zgadza, skrypt się zatrzyma.

### Krok 2. Widok analityczny w SQL (`sql/widok_zamowienia.sql`)

**Co robi:** tworzy widok `v_zamowienia` – jeden wiersz na zamówienie ze wszystkimi
wyliczeniami (czy spóźnione, o ile dni, ocena, czy sprzedawca nadał po terminie).

**Dlaczego widok:** definicja „spóźnienia” jest w jednym miejscu. Wszystkie zapytania
korzystają z tej samej definicji, więc liczby są spójne.

```sql
CAST(julianday(date(o.order_delivered_customer_date))
   - julianday(date(o.order_estimated_delivery_date)) AS INTEGER) AS dni_po_terminie
```
`julianday` zamienia datę na liczbę dni, więc różnica to liczba dni po terminie.
`date()` obcina godzinę – obiecany termin w danych to sam dzień (00:00), więc paczka
doręczona tego dnia o 15:00 jest **na czas**, a nie spóźniona. Gdyby porównywać pełne daty
z godziną, odsetek spóźnień wyszedłby ok. 8%, a nie 6,8% – warto o tym powiedzieć,
bo to pokazuje świadome decyzje.

### Krok 3. Zapytania biznesowe (`sql/analizy/`)

| Plik | Pytanie | Technika SQL |
|---|---|---|
| 01 | sprzedaż i spóźnienia miesięcznie | agregacja warunkowa `SUM(CASE…)`, funkcja okna `LAG` (zmiana m/m) |
| 02 | jaki % zamówień jest spóźniony | agregaty, `CASE` |
| 03 | ocena na czas vs po terminie, w przedziałach | `UNION ALL`, CTE |
| 04 | ile złych opinii „kosztują” spóźnienia | kilka CTE, `CROSS JOIN`, scenariusz „co by było, gdyby” |
| 05 | regiony | `JOIN` ze słownikiem, `SUM(SUM(x)) OVER ()` – udział w całości |
| 06 | sprzedawca czy przewoźnik | grupowanie po fladze, funkcje okna |
| 07 | ranking sprzedawców | CTE, `HAVING COUNT(*) >= 50`, `RANK()` |
| 08 | kategorie ze złymi opiniami | `JOIN` 4 tabel, `DISTINCT`, `HAVING` |

Fragmenty, które warto umieć wytłumaczyć:

```sql
ROUND(100.0 * SUM(z.czy_spoznione) / SUM(SUM(z.czy_spoznione)) OVER (), 1)
```
Wewnętrzne `SUM` liczy spóźnienia w danym stanie (bo jest `GROUP BY`), a zewnętrzne
`SUM(...) OVER ()` sumuje je po wszystkich stanach. Wynik to **udział stanu we wszystkich
spóźnieniach**. Dzięki temu widać, że São Paulo ma niski odsetek spóźnień (4,5%), ale przez
skalę to aż 28% wszystkich spóźnionych paczek.

```sql
HAVING COUNT(*) >= 50
```
W rankingu sprzedawców biorę tylko tych z co najmniej 50 zamówieniami. Sprzedawca
z 2 zamówieniami i 1 spóźnieniem miałby 50% – to przypadek, a nie wzorzec.

```sql
100.0 * ...
```
Mnożę przez `100.0`, a nie `100`, bo w SQLite dzielenie dwóch liczb całkowitych daje liczbę
całkowitą (`1/3 = 0`). `100.0` wymusza dzielenie dziesiętne.

### Krok 4. Power BI (`powerbi/`)

- **Model gwiazdy:** dwie tabele faktów (`zamowienia`, `pozycje`) i wymiary (`Kalendarz`,
  `stany`, `sprzedawcy`). Relacje jeden-do-wielu z filtrowaniem w jednym kierunku.
- **Dlaczego `DISTINCTCOUNT(pozycje[order_id])`:** zamówienie z trzema produktami ma trzy
  wiersze w tabeli pozycji. Gdybym liczył wiersze, policzyłbym je trzy razy.
- **Dlaczego kilka kolumn zamówienia skopiowałem do pozycji:** żeby miary dla sprzedawców
  i kategorii były proste i nie wymagały filtrowania dwukierunkowego, które w większych
  modelach bywa źródłem błędów i spowalnia raport.
- **Wartości kontrolne:** po zbudowaniu dashboardu sprawdziłem, że karty pokazują te same
  liczby co SQL (tabela w `powerbi/INSTRUKCJA.md`).

---

## 3. Pytania, które mogą paść

**Skąd wiesz, że to spóźnienie obniża ocenę, a nie np. słaby produkt?**
To korelacja, nie eksperyment. Ale trzy rzeczy przemawiają za wpływem spóźnienia:
(1) zależność „im dłuższe spóźnienie, tym niższa ocena” (1–3 dni: 3,29; 4–7 dni: 2,10;
ponad tydzień: ok. 1,7), (2) 70% ocen spóźnionych zamówień powstaje, zanim paczka dotrze,
więc klient nie widział jeszcze produktu, (3) w każdej z 22 analizowanych kategorii produktów
odsetek złych opinii jest wyższy przy spóźnieniu niż przy dostawie na czas.

**Czy różnica 4,29 vs 2,27 jest istotna statystycznie?**
Tak, i to wyraźnie: przy 89 tys. i 6,4 tys. ocen test t Welcha daje statystykę ok. 100.
Ponieważ ocena 1–5 to skala porządkowa, można też użyć testu Manna-Whitneya – wniosek
jest ten sam. W praktyce ważniejsze od istotności jest to, że różnica jest **duża**:
2 gwiazdki na 5.

**Dlaczego porównujesz daty bez godzin?**
Obiecany termin w danych to sam dzień, bez godziny. Paczka doręczona w dniu terminu jest
dla klienta na czas. Z godzinami wyszłoby ok. 8% spóźnień zamiast 6,8%.

**Co zrobiłeś z zamówieniami bez oceny albo niedostarczonymi?**
Analiza ocen obejmuje tylko zamówienia dostarczone i ocenione (95 824). Zamówienia
anulowane i niedostępne mają średnią ocenę ok. 1,5–1,8, ale to inny problem (brak towaru),
więc nie mieszam ich z terminowością.

**Dlaczego zostawiasz najnowszą opinię, a nie pierwszą albo średnią?**
Najnowsza to końcowe zdanie klienta. Takich zamówień jest ok. 0,5%, więc wybór nie zmienia
wyników – ale trzeba go było podjąć świadomie, żeby żadne zamówienie nie liczyło się podwójnie.

**Skąd wiesz, czy zawinił sprzedawca, czy przewoźnik?**
Każda pozycja ma termin nadania (`shipping_limit_date`). Jeśli sprzedawca przekazał paczkę
przewoźnikowi później – opóźnienie zaczęło się u niego. Takie zamówienia spóźniają się
w 21% przypadków, pozostałe w 5%. Dane nie mówią, który to przewoźnik, więc „transport”
oznacza wszystko po nadaniu, łącznie ze zbyt krótko obiecanym terminem.

**Co się działo w lutym–marcu 2018?**
Spóźnienia skoczyły do 14–19%, choć zamówień nie było więcej niż w styczniu. Sprzedawcy
nadawali normalnie, ale paczka jechała u przewoźnika 13 dni zamiast 8–9. Dane nie mówią
dlaczego – to byłoby pierwsze pytanie do zespołu logistyki.

**Czy spóźnienie zmniejsza szansę, że klient wróci?**
Sprawdziłem to dodatkowo: wraca 3,0% klientów, których pierwsze zamówienie przyszło na czas,
i 2,5% tych ze spóźnionym. Różnica jest w tym kierunku, ale w Olist w ogóle mało kto wraca,
więc nie budowałbym na tym głównego wniosku. Zapytanie poniżej.

```sql
WITH zakupy AS (
    SELECT klient_id, czy_spoznione,
           ROW_NUMBER() OVER (PARTITION BY klient_id ORDER BY data_zakupu) AS nr,
           COUNT(*)     OVER (PARTITION BY klient_id)                       AS liczba_zakupow
    FROM v_zamowienia
    WHERE czy_dostarczone = 1
)
SELECT czy_spoznione                                 AS pierwsze_zamowienie_spoznione,
       COUNT(*)                                      AS klienci,
       ROUND(100.0 * AVG(liczba_zakupow > 1), 1)     AS proc_wrocilo
FROM zakupy
WHERE nr = 1
GROUP BY czy_spoznione;
```

**Dlaczego SQLite, a nie np. PostgreSQL?**
Na projekt na 100 tys. wierszy SQLite w zupełności wystarcza: to jeden plik, nie wymaga
serwera, a każdy może odtworzyć wyniki jednym poleceniem. Zapytania są w standardowym SQL
(CTE, funkcje okna), więc przeniosą się na PostgreSQL czy SQL Server prawie bez zmian.

**Co byś zrobił dalej?**
- Model przewidujący ryzyko spóźnienia już w chwili zakupu (trasa, kategoria, sprzedawca,
  miesiąc) – żeby wcześniej uprzedzać klienta.
- Odległość sprzedawca–klient z tabeli geolokalizacji jako dodatkowe wyjaśnienie spóźnień.
- Analiza treści komentarzy (po portugalsku) – co dokładnie piszą klienci przy złych ocenach.
- Policzenie, jak zmieniłby się odsetek spóźnień, gdyby obiecany termin dla każdego stanu
  ustawić tak, by spóźniało się najwyżej 5% paczek, i o ile wydłużyłoby to obietnicę.

---

## 4. Słowniczek pojęć, które warto znać

- **CTE** (`WITH ... AS`) – nazwane podzapytanie; porządkuje długie zapytania.
- **Funkcja okna** (`OVER`) – liczy coś „obok” grupowania, np. udział w całości, ranking,
  wartość z poprzedniego miesiąca (`LAG`).
- **Klucz obcy** – kolumna wskazująca na wiersz w innej tabeli; baza pilnuje, żeby ten wiersz
  istniał.
- **Model gwiazdy** – układ danych w BI: tabele faktów (zdarzenia, liczby) w środku, tabele
  wymiarów (kto, gdzie, kiedy) dookoła.
- **Miara DAX** – formuła w Power BI liczona na bieżąco dla aktualnych filtrów.
