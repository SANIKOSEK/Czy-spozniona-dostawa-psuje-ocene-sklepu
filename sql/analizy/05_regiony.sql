-- Pytanie: Które stany i regiony klientów najczęściej dostają paczki po terminie?
-- Pokazujemy odsetek spóźnień (gdzie problem jest najczęstszy) ORAZ udział stanu
-- we wszystkich spóźnieniach (gdzie problem jest największy w liczbach bezwzględnych).
-- Technika: JOIN ze słownikiem stanów + funkcja okna SUM() OVER () dla udziału.

SELECT
    st.state_code                                                    AS stan,
    st.state_name                                                    AS nazwa_stanu,
    st.region_pl                                                     AS region,
    COUNT(*)                                                         AS zamowienia_dostarczone,
    SUM(z.czy_spoznione)                                             AS zamowienia_spoznione,
    ROUND(100.0 * AVG(z.czy_spoznione), 1)                           AS proc_spoznionych,
    ROUND(100.0 * SUM(z.czy_spoznione) / SUM(SUM(z.czy_spoznione)) OVER (), 1)
                                                                     AS udzial_we_wszystkich_spoznieniach_proc,
    ROUND(AVG(z.dni_dostawy), 1)                                     AS sredni_czas_dostawy_dni,
    ROUND(AVG(z.dni_obiecane), 1)                                    AS sredni_obiecany_czas_dni,
    ROUND(AVG(z.ocena), 2)                                           AS srednia_ocena
FROM v_zamowienia z
JOIN states st ON st.state_code = z.stan_klienta
WHERE z.czy_dostarczone = 1
GROUP BY st.state_code, st.state_name, st.region_pl
ORDER BY proc_spoznionych DESC;
