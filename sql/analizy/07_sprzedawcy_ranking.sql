-- Pytanie: Którzy sprzedawcy najczęściej się spóźniają?
-- Bierzemy sprzedawców z co najmniej 50 dostarczonymi zamówieniami – przy mniejszej
-- liczbie jedno-dwa spóźnienia dają losowo wysoki odsetek.
-- Zamówienie z kilkoma sprzedawcami liczy się każdemu z nich (dotyczy ~1% zamówień).
-- Technika: CTE, JOIN 3 tabel, HAVING, funkcja okna RANK().

WITH zamowienia_sprzedawcow AS (
    -- jeden wiersz = para (zamówienie, sprzedawca) + termin nadania tego sprzedawcy
    SELECT
        order_id,
        seller_id,
        MAX(shipping_limit_date) AS termin_nadania
    FROM order_items
    GROUP BY order_id, seller_id
),
statystyki AS (
    SELECT
        zs.seller_id,
        COUNT(*)                                                     AS zamowienia,
        SUM(z.czy_spoznione)                                         AS spoznione,
        AVG(z.czy_spoznione)                                         AS udzial_spoznionych,
        AVG(CASE WHEN z.data_nadania IS NULL THEN NULL
                 WHEN z.data_nadania > zs.termin_nadania THEN 1.0 ELSE 0 END)
                                                                     AS udzial_nadan_po_terminie,
        AVG(z.ocena)                                                 AS srednia_ocena
    FROM zamowienia_sprzedawcow zs
    JOIN v_zamowienia z ON z.order_id = zs.order_id
    WHERE z.czy_dostarczone = 1
    GROUP BY zs.seller_id
    HAVING COUNT(*) >= 50
)
SELECT
    RANK() OVER (ORDER BY s.udzial_spoznionych DESC)                 AS miejsce,
    substr(s.seller_id, 1, 8)                                        AS sprzedawca,
    se.seller_city                                                   AS miasto,
    se.seller_state                                                  AS stan,
    s.zamowienia                                                     AS zamowienia_dostarczone,
    s.spoznione                                                      AS zamowienia_spoznione,
    ROUND(100.0 * s.udzial_spoznionych, 1)                           AS proc_spoznionych,
    ROUND(100.0 * s.udzial_nadan_po_terminie, 1)                     AS proc_nadan_po_terminie,
    ROUND(s.srednia_ocena, 2)                                        AS srednia_ocena
FROM statystyki s
JOIN sellers se ON se.seller_id = s.seller_id
ORDER BY s.udzial_spoznionych DESC
LIMIT 15;
