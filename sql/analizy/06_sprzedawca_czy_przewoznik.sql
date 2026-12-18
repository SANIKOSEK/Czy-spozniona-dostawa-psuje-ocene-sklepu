-- Pytanie: Kto odpowiada za spóźnienia – sprzedawca czy przewoźnik?
-- Każda pozycja zamówienia ma termin, do którego sprzedawca musi przekazać paczkę
-- przewoźnikowi (shipping_limit_date). Porównujemy go z faktyczną datą nadania.
--   * nadanie po terminie -> opóźnienie zaczęło się u sprzedawcy,
--   * nadanie w terminie, a paczka i tak spóźniona -> problem po stronie transportu
--     (albo zbyt optymistycznie obiecanego terminu).

SELECT
    CASE czy_nadanie_po_terminie
        WHEN 1 THEN 'Sprzedawca nadał paczkę PO terminie'
        ELSE        'Sprzedawca nadał paczkę w terminie'
    END                                                              AS nadanie_przez_sprzedawce,
    COUNT(*)                                                         AS zamowienia,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS proc_zamowien,
    SUM(czy_spoznione)                                               AS spoznione,
    ROUND(100.0 * AVG(czy_spoznione), 1)                             AS proc_spoznionych,
    ROUND(100.0 * SUM(czy_spoznione) / SUM(SUM(czy_spoznione)) OVER (), 1)
                                                                     AS udzial_we_wszystkich_spoznieniach_proc,
    ROUND(AVG(dni_u_sprzedawcy), 1)                                  AS sr_dni_od_zakupu_do_nadania,
    ROUND(AVG(dni_u_przewoznika), 1)                                 AS sr_dni_od_nadania_do_doreczenia,
    ROUND(AVG(ocena), 2)                                             AS srednia_ocena
FROM v_zamowienia
WHERE czy_dostarczone = 1
  AND czy_nadanie_po_terminie IS NOT NULL
GROUP BY czy_nadanie_po_terminie
ORDER BY czy_nadanie_po_terminie;
