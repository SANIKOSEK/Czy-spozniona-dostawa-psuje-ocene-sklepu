"""
KROK 3 — wykresy do README.

Skrypt NIE łączy się z bazą: czyta gotowe wyniki zapytań SQL z folderu wyniki/
(pliki CSV z kroku 2). Dzięki temu wykres zawsze pokazuje dokładnie te liczby,
które zwróciło zapytanie.

Uruchomienie:
    python src/make_charts.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # rysowanie do pliku, bez okna
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.transforms import offset_copy

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "wyniki"
OUT = ROOT / "wykresy"

# Kolory: niebieski = przed terminem / neutralnie, czerwony = po terminie,
# szary = w dniu terminu i elementy pomocnicze. Para niebieski/czerwony jest
# czytelna także dla osób z zaburzeniami widzenia barw.
BLUE = "#257de0"
BLUE_LIGHT = "#84b9f3"
BLUE_DARK = "#1b64be"
RED = "#ec4647"
GRAY = "#c2c2c2"
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"

MONTHS_PL = ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": GRAY,
    "axes.labelcolor": INK_2,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})


def pl(x: float, decimals: int = 1) -> str:
    """Liczba w polskim zapisie: 6.8 -> '6,8'."""
    return f"{x:.{decimals}f}".replace(".", ",")


def thousands(n: int) -> str:
    """Separator tysięcy po polsku: 95824 -> '95 824'."""
    return f"{n:,}".replace(",", " ")


def month_label(ym: str) -> str:
    """'2017-01' -> 'sty\n2017' (pod pierwszym miesiącem roku dopisujemy rok)."""
    year, month = ym.split("-")
    return f"{MONTHS_PL[int(month) - 1]}\n{year}"


def titles(fig, title: str, subtitle: str) -> None:
    """Tytuł i podtytuł nad wykresem, wyrównane do lewej krawędzi opisów osi.

    Odstępy liczymy w punktach typograficznych, a nie w ułamkach wysokości
    rysunku – dzięki temu wyglądają tak samo na niskim i na wysokim wykresie.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = [ax.get_tightbbox(renderer) for ax in fig.axes]
    to_fig = fig.transFigure.inverted()
    x = to_fig.transform((min(b.x0 for b in boxes), 0))[0]
    y = to_fig.transform((0, max(b.y1 for b in boxes)))[1]

    sub_lines = subtitle.count("\n") + 1
    fig.text(x, y, subtitle, fontsize=10, color=INK_2, va="bottom", linespacing=1.4,
             transform=offset_copy(fig.transFigure, fig=fig, y=12, units="points"))
    fig.text(x, y, title, fontsize=14, fontweight="bold", color=INK, va="bottom",
             transform=offset_copy(fig.transFigure, fig=fig, y=12 + sub_lines * 14 + 6, units="points"))


def hgrid(ax) -> None:
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)


def vgrid(ax) -> None:
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)


# --- 1. Ocena a terminowość ----------------------------------------------------
def chart_rating_by_delay() -> None:
    df = pd.read_csv(RESULTS / "03_ocena_a_terminowosc.csv")
    buckets = df[df["kolejnosc"] >= 10].sort_values("kolejnosc")
    colors = [BLUE if n <= 13 else GRAY if n == 14 else RED for n in buckets["kolejnosc"]]
    labels = [g.replace(" przed terminem", "\nprzed\nterminem").replace(" po terminie", "\npo\nterminie")
              .replace("w dniu terminu", "w dniu\nterminu") for g in buckets["grupa"]]

    fig, ax = plt.subplots(figsize=(10, 4.6))
    bars = ax.bar(range(len(buckets)), buckets["srednia_ocena"], width=0.55, color=colors)
    for bar, value in zip(bars, buckets["srednia_ocena"]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.07, pl(value, 2),
                ha="center", va="bottom", fontsize=10, color=INK)
    ax.set_xticks(range(len(buckets)), labels, fontsize=9)
    ax.set_ylim(0, 5)
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.set_ylabel("średnia ocena (1–5)")
    hgrid(ax)

    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, GRAY, RED)]
    ax.legend(handles, ["przed terminem", "w dniu terminu", "po terminie"],
              frameon=False, loc="upper right", ncols=3, fontsize=9, labelcolor=INK_2)

    on_time = df.loc[df["kolejnosc"] == 0, "srednia_ocena"].iat[0]
    late = df.loc[df["kolejnosc"] == 1, "srednia_ocena"].iat[0]
    n = int(df.loc[df["kolejnosc"] < 10, "liczba_ocen"].sum())
    titles(fig, "Im większe spóźnienie, tym gorsza ocena: od 4,3 do poniżej 2",
           f"Średnia ocena wg dnia doręczenia względem obiecanego terminu. Na czas: {pl(on_time, 2)}, "
           f"po terminie: {pl(late, 2)} (n = {thousands(n)} ocenionych zamówień)")
    fig.savefig(OUT / "01_ocena_vs_terminowosc.png")
    plt.close(fig)


# --- 2. Sprzedaż i spóźnienia w czasie (dwa wykresy jeden pod drugim) ------------
def chart_monthly() -> None:
    df = pd.read_csv(RESULTS / "01_sprzedaz_i_terminowosc_miesiecznie.csv")
    kpi = pd.read_csv(RESULTS / "02_odsetek_spoznien.csv").iloc[0]
    x = range(len(df))
    labels = [month_label(m) if (m.endswith("-01") or i == 0) else MONTHS_PL[int(m[-2:]) - 1]
              for i, m in enumerate(df["miesiac"])]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 1.4], "hspace": 0.35})

    ax1.bar(x, df["liczba_zamowien"], width=0.6, color=BLUE_LIGHT)
    ax1.set_title("Liczba zamówień", loc="left", fontsize=10, color=INK)
    ax1.yaxis.set_major_formatter(lambda v, _: f"{v/1000:.0f} tys." if v else "0")
    hgrid(ax1)

    ax2.plot(x, df["proc_spoznionych"], color=BLUE, linewidth=2, solid_capstyle="round")
    ax2.scatter(x, df["proc_spoznionych"], s=18, color=BLUE, zorder=3, edgecolor="white", linewidth=1)
    avg = kpi["proc_spoznionych"]
    ax2.axhline(avg, color=INK_2, linewidth=1.5, linestyle=(0, (6, 4)))
    ax2.text(len(df) - 0.5, avg + 0.4, f"średnia {pl(avg)}%", ha="right", fontsize=9, color=INK_2)
    ax2.set_title("Odsetek zamówień doręczonych po terminie (%)", loc="left", fontsize=10, color=INK)
    ax2.set_ylim(0, 22)
    hgrid(ax2)

    for month, note in [("2017-11", "Black Friday\n"), ("2018-03", "")]:
        i = df.index[df["miesiac"] == month][0]
        value = df.loc[i, "proc_spoznionych"]
        ax2.annotate(f"{note}{pl(value)}%", (i, value), xytext=(-8, 2), textcoords="offset points",
                     fontsize=9, color=INK, ha="right", va="bottom")

    ax2.set_xticks(list(x), labels, fontsize=8.5)
    titles(fig, "Spóźnienia skaczą w szczytach: listopad 2017 i luty–marzec 2018",
           "Zamówienia złożone w danym miesiącu, styczeń 2017 – sierpień 2018")
    fig.savefig(OUT / "02_sprzedaz_i_spoznienia_miesiecznie.png")
    plt.close(fig)


# --- 3. Stany ---------------------------------------------------------------------
def chart_states() -> None:
    df = pd.read_csv(RESULTS / "05_regiony.csv").sort_values("proc_spoznionych")
    kpi = pd.read_csv(RESULTS / "02_odsetek_spoznien.csv").iloc[0]
    labels = [f"{s} · {n}" + (" *" if z < 100 else "")
              for s, n, z in zip(df["stan"], df["nazwa_stanu"], df["zamowienia_dostarczone"])]

    fig, ax = plt.subplots(figsize=(9, 8.2))
    y = range(len(df))
    ax.barh(y, df["proc_spoznionych"], height=0.6, color=BLUE)
    for yi, value in zip(y, df["proc_spoznionych"]):
        ax.text(value + 0.25, yi, f"{pl(value)}%", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(y), labels, fontsize=9)
    ax.tick_params(axis="y", length=0)
    avg = kpi["proc_spoznionych"]
    ax.axvline(avg, color=INK_2, linewidth=1.5, linestyle=(0, (6, 4)))
    ax.text(avg + 0.2, len(df) - 0.3, f"średnia {pl(avg)}%", fontsize=9, color=INK_2, va="bottom")
    ax.set_xlim(0, df["proc_spoznionych"].max() + 3)
    ax.set_xlabel("% zamówień doręczonych po terminie")
    vgrid(ax)
    ax.spines["left"].set_visible(False)

    sp_rj = df[df["stan"].isin(["SP", "RJ"])]["udzial_we_wszystkich_spoznieniach_proc"].sum()
    titles(fig, "Najczęściej spóźniają się dostawy na północny wschód Brazylii",
           f"Odsetek spóźnień wg stanu klienta. Uwaga na skalę: SP i RJ to razem {pl(sp_rj, 0)}% "
           f"wszystkich spóźnionych paczek.\n* mniej niż 100 dostarczonych zamówień – wynik orientacyjny")
    fig.savefig(OUT / "03_spoznienia_wg_stanow.png")
    plt.close(fig)


# --- 4. Sprzedawca czy przewoźnik ---------------------------------------------------
def chart_seller_vs_carrier() -> None:
    df = pd.read_csv(RESULTS / "06_sprzedawca_czy_przewoznik.csv")
    on_time = df[df["nadanie_przez_sprzedawce"].str.contains("w terminie")].iloc[0]
    late = df[df["nadanie_przez_sprzedawce"].str.contains("PO terminie")].iloc[0]

    fig, ax = plt.subplots(figsize=(9, 2.2))
    labels = [f"Sprzedawca nadał w terminie\n({pl(on_time['proc_zamowien'], 0)}% zamówień)",
              f"Sprzedawca nadał PO terminie\n({pl(late['proc_zamowien'], 0)}% zamówień)"]
    values = [on_time["proc_spoznionych"], late["proc_spoznionych"]]
    ax.barh([1, 0], values, height=0.38, color=[BLUE, RED])
    for yi, value in zip([1, 0], values):
        ax.text(value + 0.4, yi, f"{pl(value)}%", va="center", fontsize=10, color=INK)
    ax.set_yticks([1, 0], labels, fontsize=9.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(values) + 4)
    ax.set_xlabel("% zamówień doręczonych klientowi po terminie")
    vgrid(ax)
    ax.spines["left"].set_visible(False)
    titles(fig, "Paczka nadana przez sprzedawcę po terminie spóźnia się 4 razy częściej",
           f"Takie zamówienia to {pl(late['proc_zamowien'], 0)}% wszystkich, ale "
           f"{pl(late['udzial_we_wszystkich_spoznieniach_proc'], 0)}% spóźnień. "
           f"Pozostałe {pl(on_time['udzial_we_wszystkich_spoznieniach_proc'], 0)}% powstaje po nadaniu: "
           f"w transporcie lub przez zbyt krótki obiecany termin.")
    fig.savefig(OUT / "04_sprzedawca_czy_przewoznik.png")
    plt.close(fig)


# --- 5. Kategorie: złe opinie ogółem vs tylko przy dostawie na czas ---------------------
def chart_categories() -> None:
    df = pd.read_csv(RESULTS / "08_kategorie_zle_opinie.csv").head(12).iloc[::-1]
    y = range(len(df))

    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.hlines(y, df["proc_zlych_gdy_na_czas"], df["proc_zlych_opinii"], color=GRAY, linewidth=2)
    ax.scatter(df["proc_zlych_gdy_na_czas"], y, s=70, color=BLUE_LIGHT, zorder=3,
               edgecolor="white", linewidth=2, label="tylko zamówienia doręczone na czas")
    ax.scatter(df["proc_zlych_opinii"], y, s=70, color=BLUE_DARK, zorder=3,
               edgecolor="white", linewidth=2, label="wszystkie zamówienia")
    for yi, value in zip(y, df["proc_zlych_opinii"]):
        ax.text(value + 0.5, yi, f"{pl(value)}%", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(y), df["kategoria"], fontsize=9)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, df["proc_zlych_opinii"].max() + 3)
    ax.set_xlabel("% ocen 1–2 gwiazdki")
    vgrid(ax)
    ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2,
              fontsize=9, labelcolor=INK_2, handletextpad=0.3, borderaxespad=0.2)
    titles(fig, "Meble biurowe zbierają złe opinie nawet wtedy, gdy przyjdą na czas",
           "12 kategorii z najwyższym odsetkiem ocen 1–2 (kategorie z min. 1000 ocenionych zamówień).\n"
           "Odstęp między kropkami = ile złych opinii w kategorii dokładają spóźnienia.")
    fig.savefig(OUT / "05_kategorie_zle_opinie.png")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    chart_rating_by_delay()
    chart_monthly()
    chart_states()
    chart_seller_vs_carrier()
    chart_categories()
    for png in sorted(OUT.glob("*.png")):
        print(f"Zapisano wykres: {png.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
