# Słownik danych

## Skąd są dane

*Brazilian E-Commerce Public Dataset by Olist* – prawdziwe, zanonimizowane zamówienia
z brazylijskiego marketplace'u Olist (wrzesień 2016 – październik 2018). Olist łączy
małych sprzedawców z dużymi sklepami internetowymi; sprzedawca nadaje paczkę, a dostarcza
ją przewoźnik.

## Schemat bazy (po czyszczeniu)

```mermaid
erDiagram
    states     ||--o{ customers      : "stan klienta"
    states     ||--o{ sellers        : "stan sprzedawcy"
    customers  ||--|| orders         : "składa"
    orders     ||--o{ order_items    : "zawiera"
    orders     ||--o{ order_payments : "opłacone przez"
    orders     ||--o| order_reviews  : "oceniane w"
    products   ||--o{ order_items    : "występuje w"
    sellers    ||--o{ order_items    : "sprzedaje"
    categories ||--o{ products       : "grupuje"
```

`geolocation` łączy się z klientami i sprzedawcami po 5-cyfrowym kodzie pocztowym
(bez klucza obcego – nie każdy kod ma współrzędne).

| Tabela | Wiersze | Klucz główny | Co zawiera |
|---|---|---|---|
| `orders` | 99 441 | `order_id` | status i 5 dat zamówienia: zakup, zatwierdzenie, nadanie, doręczenie, obiecany termin |
| `order_items` | 112 650 | `order_id` + `order_item_id` | produkty w zamówieniu: sprzedawca, cena, koszt dostawy, termin nadania |
| `order_payments` | 103 886 | `order_id` + `payment_sequential` | płatności (karta, boleto, voucher), liczba rat |
| `order_reviews` | 98 673 | `order_id` | ocena 1–5, komentarz, data wysłania ankiety i odpowiedzi |
| `customers` | 99 441 | `customer_id` | klient w danym zamówieniu; `customer_unique_id` = ta sama osoba |
| `sellers` | 3 095 | `seller_id` | sprzedawca: kod pocztowy, miasto, stan |
| `products` | 32 951 | `product_id` | kategoria, wymiary, waga, liczba zdjęć |
| `categories` | 74 | `product_category_name` | nazwa kategorii po portugalsku, angielsku i polsku |
| `states` | 27 | `state_code` | stany Brazylii, region, środek geograficzny |
| `geolocation` | 19 010 | `zip_code_prefix` | współrzędne kodu pocztowego (mediana z ~1 mln punktów) |

Uwaga na `customer_id`: w danych Olist każde zamówienie dostaje nowy `customer_id`, nawet
jeśli kupuje ta sama osoba. Do liczenia klientów służy `customer_unique_id`.

## Co zostało poprawione podczas czyszczenia

Pełna lista z liczbą wierszy: [`wyniki/log_czyszczenia.csv`](../wyniki/log_czyszczenia.csv).

| Problem | Decyzja i uzasadnienie |
|---|---|
| Kody pocztowe bez zera na początku (`9790` zamiast `09790`) | Uzupełnione do 5 cyfr – inaczej nie da się ich połączyć z tabelą geolokalizacji |
| Data nadania wcześniejsza niż zakup (166) lub data doręczenia wcześniejsza niż nadanie (23) | Data nadania usunięta (NULL). Datę doręczenia zostawiam, bo jest kluczowa dla analizy |
| Kilka opinii do jednego zamówienia (551 nadmiarowych wierszy) | Zostaje najnowsza odpowiedź klienta |
| Ten sam `review_id` przy kilku zamówieniach (814) | Zostawione – jedna ankieta obejmowała kilka zamówień. Kluczem tabeli jest `order_id` |
| Status „delivered” bez daty doręczenia (8), „canceled” z datą doręczenia (6) | Zostawione, ale nie liczą się jako dostarczone |
| 610 produktów bez kategorii | Kategoria „Brak kategorii” – nie usuwam, bo to prawdziwe zamówienia |
| 2 kategorie bez tłumaczenia, literówki w angielskich nazwach | Uzupełnione i poprawione; dodane polskie nazwy |
| Literówka w nazwach kolumn (`product_name_lenght`) | Zmieniona na `length` |
| Waga produktu 0 g (4) | Zamieniona na brak – nierealna wartość |
| Liczba rat = 0 (2 płatności) | Ustawiona na 1 |
| 261 831 identycznych punktów geolokalizacji, 33 punkty poza Brazylią | Usunięte; pozostałe zagregowane do 1 wiersza na kod pocztowy |

## Widok analityczny `v_zamowienia`

Jeden wiersz = jedno zamówienie. Najważniejsze kolumny:

| Kolumna | Znaczenie |
|---|---|
| `czy_dostarczone` | 1, gdy status `delivered` i znana data doręczenia |
| `dni_dostawy` | dni od zakupu do doręczenia (z ułamkiem) |
| `dni_obiecane` | dni od zakupu do obiecanego terminu |
| `dni_po_terminie` | data doręczenia minus obiecany termin; ujemne = przed terminem |
| `czy_spoznione` | 1, gdy `dni_po_terminie > 0` |
| `przedzial_terminowosci` | 8 przedziałów, od „15+ dni przed terminem” do „15+ dni po terminie” |
| `czy_nadanie_po_terminie` | 1, gdy sprzedawca przekazał paczkę przewoźnikowi po terminie `shipping_limit_date` |
| `dni_u_sprzedawcy`, `dni_u_przewoznika` | podział czasu dostawy: zakup → nadanie → doręczenie |
| `ocena`, `czy_zla_opinia` | ocena 1–5; zła opinia = 1 lub 2 |
| `czy_ocena_przed_doreczeniem` | 1, gdy klient odpowiedział na ankietę, zanim paczka dotarła |
| `wartosc_zamowienia` | suma cen produktów + koszt dostawy (BRL) |
