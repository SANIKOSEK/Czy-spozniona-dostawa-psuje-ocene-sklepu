-- Pytanie: Jaka jest średnia ocena przy dostawie na czas, a jaka przy spóźnieniu?
--          I czy im większe spóźnienie, tym gorsza ocena?
-- Część 1 (UNION ALL, wiersze "RAZEM"): porównanie na czas vs po terminie.
-- Część 2: te same miary w przedziałach – od dostaw 15+ dni przed terminem do 15+ dni po.

WITH ocenione AS (
    SELECT *
    FROM v_zamowienia
    WHERE czy_dostarczone = 1
      AND ocena IS NOT NULL
)
SELECT
    CASE czy_spoznione WHEN 0 THEN 'RAZEM: na czas' ELSE 'RAZEM: po terminie' END AS grupa,
    czy_spoznione                                     AS kolejnosc,
    COUNT(*)                                          AS liczba_ocen,
    ROUND(AVG(ocena), 2)                              AS srednia_ocena,
    ROUND(100.0 * AVG(czy_zla_opinia), 1)             AS proc_ocen_1_2,
    ROUND(100.0 * AVG(CASE WHEN ocena = 5 THEN 1.0 ELSE 0 END), 1) AS proc_ocen_5
FROM ocenione
GROUP BY czy_spoznione

UNION ALL

SELECT
    przedzial_terminowosci,
    10 + przedzial_nr,
    COUNT(*),
    ROUND(AVG(ocena), 2),
    ROUND(100.0 * AVG(czy_zla_opinia), 1),
    ROUND(100.0 * AVG(CASE WHEN ocena = 5 THEN 1.0 ELSE 0 END), 1)
FROM ocenione
GROUP BY przedzial_terminowosci, przedzial_nr

ORDER BY kolejnosc;
