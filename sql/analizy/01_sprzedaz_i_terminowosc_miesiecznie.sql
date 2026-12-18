-- Pytanie: Jak zmieniały się sprzedaż i terminowość dostaw z miesiąca na miesiąc?
-- Zakres: styczeń 2017 – sierpień 2018 (pełne miesiące; wcześniej i później jest po kilka zamówień).
-- Sprzedaż liczymy bez zamówień anulowanych i niedostępnych.
-- Dwie ostatnie kolumny pomagają ocenić, skąd biorą się skoki spóźnień: czy sprzedawcy
-- częściej nadają paczki po terminie, czy paczki dłużej jadą u przewoźnika.
-- Technika: agregacja warunkowa (SUM/AVG z CASE) + funkcja okna LAG do zmiany m/m.

WITH miesiace AS (
    SELECT
        miesiac_zakupu                                                        AS miesiac,
        SUM(CASE WHEN status NOT IN ('canceled', 'unavailable') THEN 1 ELSE 0 END)
                                                                              AS liczba_zamowien,
        COUNT(DISTINCT CASE WHEN status NOT IN ('canceled', 'unavailable') THEN klient_id END)
                                                                              AS liczba_klientow,
        SUM(CASE WHEN status NOT IN ('canceled', 'unavailable') THEN wartosc_zamowienia END)
                                                                              AS sprzedaz_brl,
        SUM(czy_dostarczone)                                                  AS dostarczone,
        SUM(czy_spoznione)                                                    AS spoznione,
        -- skąd spóźnienia: sprzedawca (nadanie po terminie) czy transport (czas u przewoźnika)?
        AVG(CASE WHEN czy_dostarczone = 1 THEN czy_nadanie_po_terminie END)  AS udzial_nadan_po_terminie,
        AVG(dni_u_przewoznika)                                                AS sr_dni_u_przewoznika
    FROM v_zamowienia
    WHERE miesiac_zakupu BETWEEN '2017-01' AND '2018-08'
    GROUP BY miesiac_zakupu
)
SELECT
    miesiac,
    liczba_zamowien,
    liczba_klientow,
    ROUND(sprzedaz_brl, 0)                                                    AS sprzedaz_brl,
    ROUND(sprzedaz_brl / liczba_zamowien, 2)                                  AS srednia_wartosc_zamowienia_brl,
    ROUND(100.0 * (sprzedaz_brl / LAG(sprzedaz_brl) OVER (ORDER BY miesiac) - 1), 1)
                                                                              AS zmiana_sprzedazy_mdm_proc,
    dostarczone,
    spoznione,
    ROUND(100.0 * spoznione / dostarczone, 1)                                 AS proc_spoznionych,
    ROUND(100.0 * udzial_nadan_po_terminie, 1)                                AS proc_nadan_po_terminie,
    ROUND(sr_dni_u_przewoznika, 1)                                            AS sr_dni_u_przewoznika
FROM miesiace
ORDER BY miesiac;
