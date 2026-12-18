-- Pytanie: Które kategorie produktów mają najwięcej złych opinii – i czy to wina produktu,
--          czy dostawy?
-- Kolumna proc_zlych_gdy_na_czas pokazuje odsetek złych opinii TYLKO dla zamówień
-- dostarczonych na czas – to "czysta" ocena produktu/sprzedawcy, bez wpływu spóźnień.
-- Bierzemy kategorie z co najmniej 1000 ocenionych zamówień.
-- Technika: JOIN 4 tabel (pozycje -> produkty -> kategorie -> widok zamówień).

WITH zamowienia_kategorie AS (
    -- DISTINCT: zamówienie z 3 sztukami tego samego produktu liczymy w kategorii raz
    SELECT DISTINCT
        oi.order_id,
        k.category_pl AS kategoria
    FROM order_items oi
    JOIN products   p ON p.product_id = oi.product_id
    JOIN categories k ON k.product_category_name = p.product_category_name
)
SELECT
    zk.kategoria,
    COUNT(*)                                                         AS ocenione_zamowienia,
    SUM(z.czy_zla_opinia)                                            AS zle_opinie,
    ROUND(100.0 * AVG(z.czy_zla_opinia), 1)                          AS proc_zlych_opinii,
    ROUND(100.0 * AVG(CASE WHEN z.czy_spoznione = 0 THEN z.czy_zla_opinia END), 1)
                                                                     AS proc_zlych_gdy_na_czas,
    ROUND(100.0 * AVG(z.czy_spoznione), 1)                           AS proc_spoznionych,
    ROUND(AVG(z.ocena), 2)                                           AS srednia_ocena
FROM zamowienia_kategorie zk
JOIN v_zamowienia z ON z.order_id = zk.order_id
WHERE z.czy_dostarczone = 1
  AND z.ocena IS NOT NULL
GROUP BY zk.kategoria
HAVING COUNT(*) >= 1000
ORDER BY proc_zlych_opinii DESC;
