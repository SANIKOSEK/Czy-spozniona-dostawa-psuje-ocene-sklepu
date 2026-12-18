# Wyniki zapytań SQL

Plik generowany automatycznie przez `src/run_queries.py`. Treść zapytań: folder [`sql/analizy`](../sql/analizy).

## 01_sprzedaz_i_terminowosc_miesiecznie

**Jak zmieniały się sprzedaż i terminowość dostaw z miesiąca na miesiąc?**

Zapytanie: [`01_sprzedaz_i_terminowosc_miesiecznie.sql`](../sql/analizy/01_sprzedaz_i_terminowosc_miesiecznie.sql)

| miesiac | liczba_zamowien | liczba_klientow | sprzedaz_brl | srednia_wartosc_zamowienia_brl | zmiana_sprzedazy_mdm_proc | dostarczone | spoznione | proc_spoznionych | proc_nadan_po_terminie | sr_dni_u_przewoznika |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2017-01 | 787 | 753 | 136943 | 174.01 |  | 750 | 22 | 2.9 | 22.2 | 9.2 |
| 2017-02 | 1718 | 1693 | 283562 | 165.05 | 107.1 | 1653 | 49 | 3 | 17.4 | 9.6 |
| 2017-03 | 2617 | 2577 | 425618 | 162.64 | 50.1 | 2546 | 116 | 4.6 | 6.8 | 9.8 |
| 2017-04 | 2377 | 2345 | 405849 | 170.74 | -4.6 | 2303 | 151 | 6.6 | 7.3 | 11.2 |
| 2017-05 | 3640 | 3569 | 582711 | 160.09 | 43.6 | 3545 | 106 | 3 | 7.3 | 8.3 |
| 2017-06 | 3205 | 3142 | 499652 | 155.9 | -14.3 | 3135 | 95 | 3 | 7.9 | 8.9 |
| 2017-07 | 3946 | 3872 | 578754 | 146.67 | 15.8 | 3872 | 108 | 2.8 | 7.7 | 8.5 |
| 2017-08 | 4272 | 4191 | 661986 | 154.96 | 14.4 | 4193 | 122 | 2.9 | 6.8 | 8.1 |
| 2017-09 | 4227 | 4154 | 717103 | 169.65 | 8.3 | 4150 | 182 | 4.4 | 7.2 | 8.6 |
| 2017-10 | 4547 | 4481 | 764861 | 168.21 | 6.7 | 4478 | 187 | 4.2 | 7.9 | 8.4 |
| 2017-11 | 7423 | 7315 | 1173387 | 158.07 | 53.4 | 7288 | 904 | 12.4 | 12.9 | 11.1 |
| 2017-12 | 5620 | 5553 | 862300 | 153.43 | -26.5 | 5513 | 411 | 7.5 | 10.9 | 11.7 |
| 2018-01 | 7187 | 7088 | 1102475 | 153.4 | 27.9 | 7069 | 403 | 5.7 | 10.1 | 10.5 |
| 2018-02 | 6625 | 6469 | 980155 | 147.95 | -11.1 | 6555 | 926 | 14.1 | 12.2 | 13.4 |
| 2018-03 | 7168 | 7077 | 1152785 | 160.82 | 17.6 | 7003 | 1328 | 19 | 8.5 | 13 |
| 2018-04 | 6919 | 6863 | 1156635 | 167.17 | 0.3 | 6798 | 306 | 4.5 | 6 | 8.7 |
| 2018-05 | 6833 | 6775 | 1146158 | 167.74 | -0.9 | 6749 | 443 | 6.6 | 6.6 | 8.7 |
| 2018-06 | 6145 | 6106 | 1020606 | 166.09 | -11 | 6096 | 71 | 1.2 | 6.8 | 6.7 |
| 2018-07 | 6233 | 6172 | 1039817 | 166.82 | 1.9 | 6156 | 208 | 3.4 | 9 | 6.1 |
| 2018-08 | 6421 | 6380 | 997040 | 155.28 | -4.1 | 6351 | 393 | 6.2 | 9.2 | 5.2 |

## 02_odsetek_spoznien

**Jaki procent zamówień dotarł po terminie i jak duże są to spóźnienia?**

Zapytanie: [`02_odsetek_spoznien.sql`](../sql/analizy/02_odsetek_spoznien.sql)

| zamowienia_dostarczone | zamowienia_spoznione | proc_spoznionych | sredni_czas_dostawy_dni | sredni_obiecany_czas_dni | srednie_spoznienie_dni | proc_spoznien_ponad_tydzien | sredni_zapas_gdy_na_czas_dni |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 96470 | 6534 | 6.8 | 12.6 | 24.4 | 10.6 | 43.8 | 13.5 |

## 03_ocena_a_terminowosc

**Jaka jest średnia ocena przy dostawie na czas, a jaka przy spóźnieniu? I czy im większe spóźnienie, tym gorsza ocena?**

Zapytanie: [`03_ocena_a_terminowosc.sql`](../sql/analizy/03_ocena_a_terminowosc.sql)

| grupa | kolejnosc | liczba_ocen | srednia_ocena | proc_ocen_1_2 | proc_ocen_5 |
| --- | --- | --- | --- | --- | --- |
| RAZEM: na czas | 0 | 89443 | 4.29 | 9.3 | 62.3 |
| RAZEM: po terminie | 1 | 6381 | 2.27 | 62.4 | 16.5 |
| 15+ dni przed terminem | 11 | 34771 | 4.32 | 9 | 64.3 |
| 8-14 dni przed terminem | 12 | 36158 | 4.31 | 8.9 | 63 |
| 1-7 dni przed terminem | 13 | 17234 | 4.2 | 10.2 | 57.5 |
| w dniu terminu | 14 | 1280 | 4.03 | 12.4 | 50.6 |
| 1-3 dni po terminie | 15 | 1852 | 3.29 | 32.1 | 33.2 |
| 4-7 dni po terminie | 16 | 1748 | 2.1 | 67.7 | 14.1 |
| 8-14 dni po terminie | 17 | 1446 | 1.67 | 80.2 | 6.8 |
| 15+ dni po terminie | 18 | 1335 | 1.72 | 78.4 | 7.2 |

## 04_zle_opinie_przez_spoznienia

**Ile złych opinii (1–2 gwiazdki) "kosztują" platformę spóźnienia?**

Zapytanie: [`04_zle_opinie_przez_spoznienia.sql`](../sql/analizy/04_zle_opinie_przez_spoznienia.sql)

| ocenione_zamowienia | proc_zamowien_spoznionych | zle_opinie_razem | zle_opinie_przy_spoznieniu | proc_zlych_opinii_ze_spoznien | zle_opinie_do_unikniecia | proc_zlych_opinii_do_unikniecia | srednia_ocena_obecnie | srednia_ocena_bez_spoznien | proc_ocen_spoznionych_przed_doreczeniem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 95824 | 6.7 | 12272 | 3983 | 32.5 | 3392 | 27.6 | 4.16 | 4.29 | 70.1 |

## 05_regiony

**Które stany i regiony klientów najczęściej dostają paczki po terminie?**

Zapytanie: [`05_regiony.sql`](../sql/analizy/05_regiony.sql)

| stan | nazwa_stanu | region | zamowienia_dostarczone | zamowienia_spoznione | proc_spoznionych | udzial_we_wszystkich_spoznieniach_proc | sredni_czas_dostawy_dni | sredni_obiecany_czas_dni | srednia_ocena |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AL | Alagoas | Północny Wschód | 397 | 85 | 21.4 | 1.3 | 24.5 | 33.2 | 3.85 |
| MA | Maranhão | Północny Wschód | 717 | 125 | 17.4 | 1.9 | 21.6 | 31.1 | 3.83 |
| SE | Sergipe | Północny Wschód | 335 | 51 | 15.2 | 0.8 | 21.5 | 31.5 | 3.91 |
| PI | Piauí | Północny Wschód | 476 | 66 | 13.9 | 1 | 19.5 | 30.7 | 3.99 |
| CE | Ceará | Północny Wschód | 1279 | 176 | 13.8 | 2.7 | 21.3 | 32 | 3.94 |
| BA | Bahia | Północny Wschód | 3256 | 396 | 12.2 | 6.1 | 19.3 | 30.1 | 3.93 |
| RR | Roraima | Północ | 41 | 5 | 12.2 | 0.1 | 29.4 | 46.6 | 3.9 |
| RJ | Rio de Janeiro | Południowy Wschód | 12350 | 1495 | 12.1 | 22.9 | 15.3 | 27 | 3.97 |
| PA | Pará | Północ | 946 | 106 | 11.2 | 1.6 | 23.8 | 37.8 | 3.91 |
| ES | Espírito Santo | Południowy Wschód | 1995 | 214 | 10.7 | 3.3 | 15.8 | 26.2 | 4.08 |
| PB | Paraíba | Północny Wschód | 517 | 54 | 10.4 | 0.8 | 20.4 | 33.6 | 4.08 |
| TO | Tocantins | Północ | 274 | 27 | 9.9 | 0.4 | 17.7 | 29.7 | 4.15 |
| MS | Mato Grosso do Sul | Środkowy Zachód | 701 | 68 | 9.7 | 1 | 15.6 | 26.6 | 4.16 |
| PE | Pernambuco | Północny Wschód | 1593 | 153 | 9.6 | 2.3 | 18.4 | 31.7 | 4.08 |
| RN | Rio Grande do Norte | Północny Wschód | 474 | 44 | 9.3 | 0.7 | 19.3 | 32.9 | 4.15 |
| SC | Santa Catarina | Południe | 3546 | 291 | 8.2 | 4.5 | 15 | 26.4 | 4.13 |
| GO | Goiás | Środkowy Zachód | 1957 | 128 | 6.5 | 2 | 15.6 | 27.7 | 4.11 |
| RS | Rio Grande do Sul | Południe | 5344 | 325 | 6.1 | 5 | 15.3 | 29.2 | 4.18 |
| MT | Mato Grosso | Środkowy Zachód | 886 | 53 | 6 | 0.8 | 18.1 | 32.4 | 4.15 |
| DF | Distrito Federal | Środkowy Zachód | 2080 | 118 | 5.7 | 1.8 | 13 | 24.9 | 4.13 |
| MG | Minas Gerais | Południowy Wschód | 11354 | 519 | 4.6 | 7.9 | 12 | 25.2 | 4.19 |
| SP | São Paulo | Południowy Wschód | 40494 | 1820 | 4.5 | 27.9 | 8.8 | 19.8 | 4.25 |
| PR | Paraná | Południe | 4923 | 199 | 4 | 3 | 12 | 25.3 | 4.24 |
| AC | Acre | Północ | 80 | 3 | 3.8 | 0 | 21 | 41.7 | 4.09 |
| AP | Amapá | Północ | 67 | 2 | 3 | 0 | 27.2 | 46.9 | 4.24 |
| RO | Rondônia | Północ | 243 | 7 | 2.9 | 0.1 | 19.4 | 39.4 | 4.17 |
| AM | Amazonas | Północ | 145 | 4 | 2.8 | 0.1 | 26.4 | 45.9 | 4.24 |

## 06_sprzedawca_czy_przewoznik

**Kto odpowiada za spóźnienia – sprzedawca czy przewoźnik?**

Zapytanie: [`06_sprzedawca_czy_przewoznik.sql`](../sql/analizy/06_sprzedawca_czy_przewoznik.sql)

| nadanie_przez_sprzedawce | zamowienia | proc_zamowien | spoznione | proc_spoznionych | udzial_we_wszystkich_spoznieniach_proc | sr_dni_od_zakupu_do_nadania | sr_dni_od_nadania_do_doreczenia | srednia_ocena |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sprzedawca nadał paczkę w terminie | 87585 | 91 | 4717 | 5.4 | 72.2 | 2.6 | 9.3 | 4.2 |
| Sprzedawca nadał paczkę PO terminie | 8696 | 9 | 1814 | 20.9 | 27.8 | 9.7 | 9.9 | 3.7 |

## 07_sprzedawcy_ranking

**Którzy sprzedawcy najczęściej się spóźniają?**

Zapytanie: [`07_sprzedawcy_ranking.sql`](../sql/analizy/07_sprzedawcy_ranking.sql)

| miejsce | sprzedawca | miasto | stan | zamowienia_dostarczone | zamowienia_spoznione | proc_spoznionych | proc_nadan_po_terminie | srednia_ocena |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 54965bbe | foz do iguacu | PR | 73 | 22 | 30.1 | 53.4 | 3.14 |
| 2 | beadbee3 | guarulhos | SP | 64 | 15 | 23.4 | 28.1 | 3.91 |
| 3 | a49928bc | sao paulo | SP | 96 | 21 | 21.9 | 55.2 | 3.03 |
| 4 | 712e6ed8 | videira | SC | 77 | 16 | 20.8 | 19.5 | 3.39 |
| 5 | 06a2c3af | sao luis | MA | 389 | 74 | 19 | 31.4 | 4.01 |
| 6 | 002100f7 | franca | SP | 50 | 9 | 18 | 8 | 3.96 |
| 6 | ea566164 | sao paulo | SP | 50 | 9 | 18 | 8 | 3.78 |
| 8 | cac4c8e7 | indaiatuba | SP | 74 | 13 | 17.6 | 29.7 | 3.56 |
| 9 | 6039e272 | osasco | SP | 63 | 11 | 17.5 | 34.9 | 3.73 |
| 10 | 88460e8e | maringa | PR | 246 | 42 | 17.1 | 48 | 3.43 |
| 11 | 1ca7077d | santana de parnaiba | SP | 108 | 18 | 16.7 | 50.9 | 2.39 |
| 12 | d20b021d | ibitinga | SP | 86 | 14 | 16.3 | 18.6 | 3.75 |
| 13 | bbad7e51 | sao paulo | SP | 68 | 11 | 16.2 | 36.8 | 3.18 |
| 14 | 0b35c634 | teixeira soares | PR | 50 | 8 | 16 | 8 | 3.41 |
| 14 | b17b679f | ribeirao preto | SP | 50 | 8 | 16 | 18 | 3.98 |

## 08_kategorie_zle_opinie

**Które kategorie produktów mają najwięcej złych opinii – i czy to wina produktu, czy dostawy?**

Zapytanie: [`08_kategorie_zle_opinie.sql`](../sql/analizy/08_kategorie_zle_opinie.sql)

| kategoria | ocenione_zamowienia | zle_opinie | proc_zlych_opinii | proc_zlych_gdy_na_czas | proc_spoznionych | srednia_ocena |
| --- | --- | --- | --- | --- | --- | --- |
| Meble biurowe | 1244 | 273 | 21.9 | 18.5 | 8 | 3.64 |
| Brak kategorii | 1382 | 241 | 17.4 | 13.4 | 7.2 | 4.01 |
| Pościel, stół i łazienka | 9177 | 1471 | 16 | 12.2 | 7.3 | 4 |
| Meble i dekoracje | 6260 | 961 | 15.4 | 11.9 | 7 | 4.06 |
| Komputery i akcesoria | 6498 | 945 | 14.5 | 11.4 | 6.3 | 4.08 |
| Artykuły dziecięce | 2787 | 398 | 14.3 | 9.7 | 7.9 | 4.1 |
| Telefony komórkowe | 4069 | 575 | 14.1 | 11 | 7.1 | 4.05 |
| Zegarki i prezenty | 5452 | 747 | 13.7 | 9.9 | 7.2 | 4.12 |
| Elektronika | 2498 | 330 | 13.2 | 9.4 | 7.6 | 4.12 |
| Motoryzacja | 3791 | 493 | 13 | 9.3 | 7.2 | 4.15 |
| Narzędzia ogrodowe | 3428 | 420 | 12.3 | 8.8 | 6.4 | 4.18 |
| Perfumy | 3076 | 362 | 11.8 | 8.2 | 6.5 | 4.26 |
| Artykuły gospodarstwa domowego | 5709 | 675 | 11.8 | 9 | 5.3 | 4.19 |
| Zdrowie i uroda | 8601 | 985 | 11.5 | 7.5 | 7.4 | 4.23 |
| Zabawki | 3773 | 430 | 11.4 | 7.7 | 6.1 | 4.24 |
| Sport i rekreacja | 7485 | 852 | 11.4 | 7.7 | 6.5 | 4.23 |
| Gadżety | 3531 | 398 | 11.3 | 8.1 | 5.8 | 4.22 |
| Konsole i gry | 1009 | 112 | 11.1 | 8 | 5.8 | 4.18 |
| Artykuły zoologiczne | 1680 | 179 | 10.7 | 8 | 5 | 4.27 |
| Moda: torebki i akcesoria | 1811 | 184 | 10.2 | 7.1 | 5.6 | 4.24 |
| Artykuły papiernicze | 2251 | 226 | 10 | 6.4 | 6.5 | 4.3 |
| Walizki i akcesoria | 1015 | 83 | 8.2 | 5.9 | 4.2 | 4.37 |
