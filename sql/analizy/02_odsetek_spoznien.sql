-- Pytanie: Jaki procent zamówień dotarł po terminie i jak duże są to spóźnienia?
-- Bierzemy tylko zamówienia faktycznie dostarczone (status 'delivered' + data doręczenia).
-- "Po terminie" = doręczone późniejszego dnia niż obiecany termin.

SELECT
    COUNT(*)                                                         AS zamowienia_dostarczone,
    SUM(czy_spoznione)                                               AS zamowienia_spoznione,
    ROUND(100.0 * AVG(czy_spoznione), 1)                             AS proc_spoznionych,
    ROUND(AVG(dni_dostawy), 1)                                       AS sredni_czas_dostawy_dni,
    ROUND(AVG(dni_obiecane), 1)                                      AS sredni_obiecany_czas_dni,
    ROUND(AVG(CASE WHEN czy_spoznione = 1 THEN dni_po_terminie END), 1)
                                                                     AS srednie_spoznienie_dni,
    ROUND(100.0 * AVG(CASE WHEN czy_spoznione = 1 THEN
                      CASE WHEN dni_po_terminie > 7 THEN 1.0 ELSE 0 END END), 1)
                                                                     AS proc_spoznien_ponad_tydzien,
    -- Ile dni "zapasu" daje obiecany termin, gdy paczka przychodzi na czas?
    ROUND(AVG(CASE WHEN czy_spoznione = 0 THEN -dni_po_terminie END), 1)
                                                                     AS sredni_zapas_gdy_na_czas_dni
FROM v_zamowienia
WHERE czy_dostarczone = 1;
