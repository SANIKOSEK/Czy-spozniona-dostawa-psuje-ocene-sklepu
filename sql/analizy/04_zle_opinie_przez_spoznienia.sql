-- Pytanie: Ile złych opinii (1–2 gwiazdki) "kosztują" platformę spóźnienia?
-- Liczymy:
--   * jaka część wszystkich złych opinii dotyczy spóźnionych zamówień,
--   * ile złych opinii by zniknęło, gdyby spóźnione zamówienia oceniano tak jak te na czas,
--   * jaka byłaby wtedy średnia ocena platformy,
--   * ile ocen spóźnionych zamówień klient wystawił, ZANIM paczka do niego dotarła.

WITH ocenione AS (
    SELECT *
    FROM v_zamowienia
    WHERE czy_dostarczone = 1
      AND ocena IS NOT NULL
),
na_czas AS (
    SELECT AVG(ocena) AS srednia, AVG(czy_zla_opinia) AS udzial_zlych
    FROM ocenione
    WHERE czy_spoznione = 0
),
podsumowanie AS (
    SELECT
        COUNT(*)                                                        AS oceny,
        SUM(czy_spoznione)                                              AS oceny_spoznionych,
        SUM(czy_zla_opinia)                                             AS zle_opinie,
        SUM(CASE WHEN czy_spoznione = 1 THEN czy_zla_opinia ELSE 0 END) AS zle_opinie_spoznionych,
        AVG(ocena)                                                      AS srednia_ocena,
        AVG(CASE WHEN czy_spoznione = 1 THEN czy_ocena_przed_doreczeniem END)
                                                                        AS udzial_ocen_przed_doreczeniem
    FROM ocenione
)
SELECT
    p.oceny                                                             AS ocenione_zamowienia,
    ROUND(100.0 * p.oceny_spoznionych / p.oceny, 1)                     AS proc_zamowien_spoznionych,
    p.zle_opinie                                                        AS zle_opinie_razem,
    p.zle_opinie_spoznionych                                            AS zle_opinie_przy_spoznieniu,
    ROUND(100.0 * p.zle_opinie_spoznionych / p.zle_opinie, 1)           AS proc_zlych_opinii_ze_spoznien,
    -- gdyby spóźnione zamówienia miały taki odsetek złych opinii jak te na czas:
    ROUND(p.zle_opinie_spoznionych - p.oceny_spoznionych * n.udzial_zlych, 0)
                                                                        AS zle_opinie_do_unikniecia,
    ROUND(100.0 * (p.zle_opinie_spoznionych - p.oceny_spoznionych * n.udzial_zlych) / p.zle_opinie, 1)
                                                                        AS proc_zlych_opinii_do_unikniecia,
    ROUND(p.srednia_ocena, 2)                                           AS srednia_ocena_obecnie,
    ROUND((p.srednia_ocena * p.oceny
           - (SELECT SUM(ocena) FROM ocenione WHERE czy_spoznione = 1)
           + p.oceny_spoznionych * n.srednia) / p.oceny, 2)             AS srednia_ocena_bez_spoznien,
    ROUND(100.0 * p.udzial_ocen_przed_doreczeniem, 1)                   AS proc_ocen_spoznionych_przed_doreczeniem
FROM podsumowanie p
CROSS JOIN na_czas n;
