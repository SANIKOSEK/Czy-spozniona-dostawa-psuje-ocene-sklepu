-- =====================================================================
-- Widok analityczny v_zamowienia — JEDEN WIERSZ = JEDNO ZAMÓWIENIE
--
-- Po co widok? Wszystkie zapytania biznesowe potrzebują tych samych
-- wyliczeń (czy zamówienie się spóźniło, o ile dni, jaka była ocena).
-- Zamiast powtarzać je w każdym zapytaniu, liczymy je raz tutaj.
-- Dzięki temu definicja "spóźnienia" jest w jednym miejscu i wszędzie
-- taka sama.
--
-- Definicje:
--   * zamówienie dostarczone  = status 'delivered' i znana data doręczenia,
--   * zamówienie spóźnione    = doręczone PÓŹNIEJSZEGO DNIA niż obiecany
--                               (porównujemy daty bez godzin, bo obiecany
--                               termin w danych to sam dzień, bez godziny),
--   * zła opinia              = ocena 1 lub 2 gwiazdki,
--   * nadanie po terminie     = sprzedawca przekazał paczkę przewoźnikowi
--                               później niż wymagany termin nadania.
-- =====================================================================

DROP VIEW IF EXISTS v_zamowienia;

CREATE VIEW v_zamowienia AS
WITH pozycje AS (
    -- Zamówienie może mieć kilka pozycji (produktów), więc najpierw
    -- zwijamy tabelę order_items do jednego wiersza na zamówienie.
    SELECT
        order_id,
        COUNT(*)                   AS liczba_pozycji,
        COUNT(DISTINCT seller_id)  AS liczba_sprzedawcow,
        SUM(price)                 AS wartosc_produktow,
        SUM(freight_value)         AS koszt_dostawy,
        MAX(shipping_limit_date)   AS termin_nadania
    FROM order_items
    GROUP BY order_id
),
baza AS (
    SELECT
        o.order_id,
        c.customer_unique_id                         AS klient_id,
        c.customer_state                             AS stan_klienta,
        o.order_status                               AS status,
        o.order_purchase_timestamp                   AS data_zakupu,
        substr(o.order_purchase_timestamp, 1, 7)     AS miesiac_zakupu,
        o.order_delivered_carrier_date               AS data_nadania,
        o.order_delivered_customer_date              AS data_doreczenia,
        o.order_estimated_delivery_date              AS termin_obiecany,
        p.termin_nadania,
        p.liczba_pozycji,
        p.liczba_sprzedawcow,
        p.wartosc_produktow,
        p.koszt_dostawy,
        p.wartosc_produktow + p.koszt_dostawy        AS wartosc_zamowienia,
        r.review_score                               AS ocena,
        r.review_answer_timestamp                    AS data_odpowiedzi_na_ankiete,
        CASE WHEN o.order_status = 'delivered'
              AND o.order_delivered_customer_date IS NOT NULL
             THEN 1 ELSE 0 END                       AS czy_dostarczone,
        -- różnica w dniach między doręczeniem a obiecanym terminem:
        -- liczba ujemna = przed terminem, 0 = w dniu terminu, dodatnia = spóźnienie
        CAST(julianday(date(o.order_delivered_customer_date))
           - julianday(date(o.order_estimated_delivery_date)) AS INTEGER)
                                                     AS dni_po_terminie
    FROM orders o
    JOIN customers c          ON c.customer_id = o.customer_id
    LEFT JOIN pozycje p       ON p.order_id    = o.order_id
    LEFT JOIN order_reviews r ON r.order_id    = o.order_id
)
SELECT
    b.*,

    -- Czasy dostawy liczymy tylko dla zamówień dostarczonych (inaczej NULL)
    CASE WHEN czy_dostarczone = 1 THEN
        ROUND(julianday(data_doreczenia) - julianday(data_zakupu), 2) END
                                                     AS dni_dostawy,
    CASE WHEN czy_dostarczone = 1 THEN
        CAST(julianday(date(termin_obiecany)) - julianday(date(data_zakupu)) AS INTEGER) END
                                                     AS dni_obiecane,
    CASE WHEN czy_dostarczone = 1 AND data_nadania IS NOT NULL THEN
        ROUND(julianday(data_nadania) - julianday(data_zakupu), 2) END
                                                     AS dni_u_sprzedawcy,
    CASE WHEN czy_dostarczone = 1 AND data_nadania IS NOT NULL THEN
        ROUND(julianday(data_doreczenia) - julianday(data_nadania), 2) END
                                                     AS dni_u_przewoznika,

    CASE WHEN czy_dostarczone = 1 THEN
        CASE WHEN dni_po_terminie > 0 THEN 1 ELSE 0 END END
                                                     AS czy_spoznione,

    -- Przedziały terminowości. Numer na początku służy do sortowania
    -- (w Power BI: "Sortuj według kolumny" -> przedzial_nr).
    CASE WHEN czy_dostarczone = 1 THEN
        CASE
            WHEN dni_po_terminie <= -15 THEN 1
            WHEN dni_po_terminie <= -8  THEN 2
            WHEN dni_po_terminie <= -1  THEN 3
            WHEN dni_po_terminie =   0  THEN 4
            WHEN dni_po_terminie <=  3  THEN 5
            WHEN dni_po_terminie <=  7  THEN 6
            WHEN dni_po_terminie <= 14  THEN 7
            ELSE 8
        END END                                      AS przedzial_nr,
    CASE WHEN czy_dostarczone = 1 THEN
        CASE
            WHEN dni_po_terminie <= -15 THEN '15+ dni przed terminem'
            WHEN dni_po_terminie <= -8  THEN '8-14 dni przed terminem'
            WHEN dni_po_terminie <= -1  THEN '1-7 dni przed terminem'
            WHEN dni_po_terminie =   0  THEN 'w dniu terminu'
            WHEN dni_po_terminie <=  3  THEN '1-3 dni po terminie'
            WHEN dni_po_terminie <=  7  THEN '4-7 dni po terminie'
            WHEN dni_po_terminie <= 14  THEN '8-14 dni po terminie'
            ELSE '15+ dni po terminie'
        END END                                      AS przedzial_terminowosci,

    -- Czy sprzedawca nadał paczkę po wymaganym terminie?
    CASE WHEN data_nadania IS NULL OR termin_nadania IS NULL THEN NULL
         WHEN data_nadania > termin_nadania THEN 1 ELSE 0 END
                                                     AS czy_nadanie_po_terminie,

    CASE WHEN ocena IS NULL THEN NULL
         WHEN ocena <= 2 THEN 1 ELSE 0 END           AS czy_zla_opinia,

    -- Czy klient wystawił ocenę, ZANIM paczka do niego dotarła?
    CASE WHEN czy_dostarczone = 1 AND ocena IS NOT NULL THEN
        CASE WHEN data_odpowiedzi_na_ankiete < data_doreczenia THEN 1 ELSE 0 END END
                                                     AS czy_ocena_przed_doreczeniem
FROM baza b;
