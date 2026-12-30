"""Merkt das Maß den Fortschritt? - interaktive Demo zu offener Evolution und neutralem Schatten
Sebastian Hanisch - Operations Research und Machine Learning

Zwei Welten mit Auslese (endlose Treppe, wanderndes Ziel), jede mit einem Schatten ohne Auslese; zwei Maße für „neue Aktivität“ nach
Bedau u. a. (1998) und Maley (1999). Die Zahlen über 100 Läufe stehen in daten/nsc_daten.json (erzeugt von nsc_erzeugen.py).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden

import streamlit as st

import nsc_constants as C
import nsc_evaluation as ev
import nsc_masse as M
from nsc_layout import dunkles_design, kopf_css
from nsc_presets import (
    anderer_lauf,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from nsc_visualization import build_fortschritt, build_punkte

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Merkt das Maß den Fortschritt? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=60)
def _kurve(welt, lauf):
    return ev.fortschrittskurve(welt, lauf)


def tausend(n):
    return f"{n:,}".replace(",", ".")


def dez(x, stellen=1):
    return f"{x:.{stellen}f}".replace(".", ",")


st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧬 Merkt das Maß den Fortschritt?")
st.markdown(
    """
In beiden Welten werden Lebewesen **ausgelesen**: Wer besser ist, bekommt mehr Nachkommen. In der einen gibt es immer eine nächste Stufe. In der
anderen jagen sie einem Ziel nach, das sich laufend verschiebt. Ein Messgerät zählt **Varianten**, also Lebewesen mit gleichem Erbgut: solche, die
lange überleben, oder solche, die jung schon häufig sind. Ob das viel ist, zeigt der **Schatten**: derselbe Aufbau, nur werden die Eltern ausgelost.
**Findet man so die Welt, die vorankommt?**
"""
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre Einstellungen wider, zum Teilen einfach kopieren.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    mass = st.radio("Welche Varianten zählt das Maß?", list(C.MASSE), format_func=C.MASS_NAMEN.get, key="mass_radio",
                    help="Zwei Maße aus der Literatur, die Gleichungsnummern stammen aus Maley (1999).")
    stufe = st.radio("Schwelle", list(M.STUFEN), format_func=C.STUFEN_NAMEN.get, horizontal=True, key="stufe_radio",
                     help="So selten ist im Schatten, was das Maß zählt. Kleiner heißt strenger.")
    lauf = st.slider("Lauf", 1, C.LAEUFE, key="lauf_slider", help="Lauf i nutzt den Zufalls-Seed i − 1, sein Schatten 2000 + i − 1.")
    st.button("🎲 Anderer Lauf", width="stretch", on_click=anderer_lauf)

sync_query_params({"mass_radio": mass, "stufe_radio": stufe, "lauf_slider": int(lauf)})

a_t, p_t = ev.schwelle("treppe", stufe)
a_z, p_z = ev.schwelle("ziel", stufe)

with st.expander("So funktioniert der Vergleich mit dem Schatten", expanded=True):
    if mass == "lang":
        zaehlt = (f"Jetzt gewählt: Das Maß zählt Varianten, die **{a_t} Generationen alt** werden (beim wandernden Ziel {a_z}). Im Schatten "
                  f"werden höchstens {C.STUFEN_NAMEN[stufe]} der Varianten so alt.")
    else:
        zaehlt = (f"Jetzt gewählt: Das Maß zählt Varianten, die **jünger als {a_t} Generationen** sind und **mehr als {p_t} Exemplare** haben "
                  f"(beim wandernden Ziel {a_z} und {p_z}). Im Schatten werden höchstens {C.STUFEN_NAMEN[stufe]} der Varianten so alt, und höchstens "
                  f"{C.STUFEN_NAMEN[stufe]} sind jung so häufig.")
    st.markdown(
        f"""
1. Jede Welt läuft zweimal: **mit Auslese** und als **Schatten**, mit derselben Änderungsregel, aber ausgelosten Eltern.
2. Das Maß zählt in beiden dasselbe. Nur was **über dem Schatten** liegt, soll etwas bedeuten. Ein einzelner Lauf entscheidet dabei wenig: Auch von zwei
   Läufen ganz ohne Auslese liegt der erste in 37 bis 59 von 100 Fällen höher.
3. Was als lange oder häufig gilt, legt die **Schwelle** fest. {zaehlt}
"""
    )

# --- Welche Welt kommt voran? ---------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Welche Welt kommt voran?")
BESCHREIBUNG = {
    "treppe": "Jede höhere Stufe bringt 10 % mehr Nachkommen. Eine von 33 Änderungen hebt die Stufe. Nach oben ist offen.",
    "ziel": "Jeder Treffer im Ziel aus 32 Bit bringt 10 % mehr Nachkommen. Alle 20 Generationen ändert sich ein Bit des Ziels.",
}
for spalte, welt in zip(st.columns(2), ev.WELTEN):
    with spalte:
        st.markdown(f"**{C.WELT_NAMEN[welt]}**")
        st.caption(BESCHREIBUNG[welt])
        with st.spinner("Rechne den Lauf nach …"):
            kurve = _kurve(welt, int(lauf))
        st.plotly_chart(build_fortschritt(welt, kurve), width="stretch", key=f"fortschritt_{welt}")
        st.markdown(f"**{ev.kennzahl(welt, int(lauf))}**")
        w, s = ev.werte(welt, mass, stufe)[int(lauf) - 1]
        mit, ohne = ev.zahl_paar(w, s)
        st.caption(f"Maß in diesem Lauf: {mit} mit Auslese, {ohne} im Schatten.")
st.caption(f"Das Maß mittelt über die Generationen {tausend(M.AB + 1)} bis 2.000. Beim wandernden Ziel sind nie mehr als 32 Treffer möglich.")

# --- Was meldet das Maß? --------------------------------------------------------------------------------------------------------------------

st.markdown("## 📏 Was meldet das Maß?")
st.markdown("Jeder Punkt ist ein Lauf: **Maß der Welt minus Maß ihres Schattens.** Rechts der Linie heißt: Das Maß meldet etwas. Der große Punkt ist der gewählte Lauf.")
differenzen = {welt: ev.differenzen(welt, mass, stufe) for welt in ev.WELTEN}
st.plotly_chart(build_punkte(differenzen, int(lauf)), width="stretch", key="punkte")
z = ev.zaehlung(mass, stufe)
m1, m2 = st.columns(2)
m1.metric("Endlose Treppe: über dem Schatten", f"{z.treppe} von {C.LAEUFE}")
m2.metric("Wanderndes Ziel: über dem Schatten", f"{z.ziel} von {C.LAEUFE}")
leer_t, leer_z = ev.ohne_auslese(mass, stufe)
st.caption(f"Zum Vergleich ganz ohne Auslese: Ein Schatten liegt über einem zweiten Schatten in {leer_t} (Treppe) und {leer_z} (Ziel) von "
           f"{C.LAEUFE} Läufen. So viel ergibt schon der Zufall.")
art, text = ev.verdict_lauf(mass, stufe, int(lauf))
getattr(st, art)(text)

st.markdown("---")

# --- Alle Maße und Schwellen ----------------------------------------------------------------------------------------------------------------

with st.expander("🔬 Alle Maße und Schwellen"):
    zeilen = ["| Maß | Schwelle | Treppe | Ziel | nur Treppe | nur Ziel | beide | keine |", "|---|---|---|---|---|---|---|---|"]
    for m in ("lang", "jung"):
        for s in M.STUFEN:
            x = ev.zaehlung(m, s)
            zeilen.append(f"| {C.MASS_NAMEN[m]} | {C.STUFEN_NAMEN[s]} | {x.treppe} | {x.ziel} | {x.nur_treppe} | {x.nur_ziel} | {x.beide} | {x.keine} |")
    st.markdown("Läufe von 100, in denen die Welt über ihrem Schatten liegt:\n\n" + "\n".join(zeilen))
    j = ev.zaehlung("jung", "1%")
    st.markdown(
        f"Die bloße Zahl der Läufe verschweigt die Höhe: Bei „jung schon häufig“ und 1 % liegt das wandernde Ziel in "
        f"{j.ziel_hoeher} von 100 Läufen weiter über seinem Schatten als die Treppe über ihrem."
    )
    st.markdown("**Fortschritt, Median über die 100 Läufe**")
    zeilen = ["| Welt | Stand bei Generation 200 | am Ende | neuer Höchststand ab Generation 1.000 (kleinster bis größter) |", "|---|---|---|---|"]
    for welt, einheit in (("treppe", "Stufe"), ("ziel", "Treffer")):
        f = ev.fortschritt_mediane(welt)
        for seite, name in (("welt", C.WELT_NAMEN[welt]), ("schatten", "ihr Schatten" if welt == "treppe" else "sein Schatten")):
            x = f[seite]
            zeilen.append(f"| {name} ({einheit}) | {x['bei200']:g} | {x['ende']:g} | {x['zuwachs']:g} ({x['zuwachs_min']} bis {x['zuwachs_max']}) |")
    st.markdown("\n".join(zeilen))
    decken = [r["welt"]["decke_ab"] + 1 for r in ev.daten()["laeufe"]["ziel"]]
    st.markdown(
        f"Das wandernde Ziel erreicht in allen 100 Läufen 32 Treffer, erstmals zwischen Generation {tausend(min(decken))} und {tausend(max(decken))}. "
        "Anfangs kommen seine Treffer schnell; danach kann es keinen neuen Höchststand mehr geben."
    )

# --- Von Hand -------------------------------------------------------------------------------------------------------------------------------

with st.expander("✋ Von Hand"):
    st.markdown(
        """
Vier Lebewesen, fünf Generationen, jeder Buchstabe eine Variante. Hier gilt „alt“ ab **3** Generationen und „häufig“ ab **2** Exemplaren.

| Generation | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Lebewesen | AAAB | AABB | ACBB | CCBB | CCCD |
| Jung und häufig | A | A, B | keine (B ist schon 3, die anderen gibt es nur einmal) | C | keine |

* **Lange überleben (Gl. 3):** Neu 3 Generationen alt wird nur C, in der fünften Generation; A und B waren schon am Anfang da. Gezählt wird das
  Alter 3, geteilt durch die 2 Varianten dieser Generation: **1,5**.
* **Jung schon häufig (Gl. 6):** je Generation 1, 2, 0, 1, 0 Varianten, zusammen **4**.

In der App werden beide Werte über alle Generationen des Fensters gemittelt.
"""
    )

# --- Grenzen --------------------------------------------------------------------------------------------------------------------------------

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(
        """
* **Die Schwelle entscheidet.** Die Quellen setzen die Altersschwelle dort, wo sich die Altersverteilungen von Welt und Schatten schneiden; hier
  sind es feste Anteile.
* **Maleys Ersatzmaß** (jung und häufig) ist ein Vorschlag, den Maley in diesem Aufsatz nicht gemessen hat. Seine beiden Grenzen sollen aus dem
  Vergleich mit dem Schatten kommen; die genaue Regel ist hier selbst gewählt.
* **Wer vorankommen kann, steht vorher fest:** Die Treppe ist nach oben offen, beim Ziel ist nach 32 Treffern Schluss.
* **Andere Einstellungen können das Bild kippen** (Tabelle unten): bei „jung schon häufig, 5 %“ eine Änderungsrate von 0,5 und ein Zielwechsel
  alle 5 Generationen, bei „lange überleben, 1 %“ ein Vorteil von 0,3 und eine Änderungsrate von 0,02.
* Gezählt werden **ganze Erbgute**, nicht einzelne Gene. Was mit Genen herauskäme, zeigt diese Demo nicht.
* Änderungen kippen Bits, eine verschwundene Variante kann wiederkommen und zählt dann neu.
* Kein Urteil über andere Modelle oder die Biosphäre. „Vorankommen“ heißt hier nur Stufe oder Treffer.
"""
    )
    zeilen = ["| Andere Einstellung | Treppe | Ziel |", "|---|---|---|",
              f"| wie oben (200 Lebewesen, Änderung 0,1, Vorteil 0,1, 32 Bit, Zielwechsel alle 20) | {z.treppe} | {z.ziel} |"]
    for g in ev.gegenproben(mass, stufe):
        zeilen.append(f"| {g['einstellung']} | {'–' if g['treppe'] is None else g['treppe']} | {g['ziel']} |")
    st.markdown(f"**Andere Einstellungen**, {C.MASS_NAMEN[mass]}, Schwelle {C.STUFEN_NAMEN[stufe]} (Läufe von 100 über dem Schatten; "
                "die Schwellen sind je Einstellung neu aus dem Schatten bestimmt):\n\n" + "\n".join(zeilen))

# --- Mathematik -----------------------------------------------------------------------------------------------------------------------------

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        """
**Lesehilfe**

| Zeichen | Bedeutung |
|---|---|
| $N = 200$ | Lebewesen je Generation |
| $f_j$ | Gewicht des Lebewesens $j$ als Elternteil |
| $D(t)$ | verschiedene Varianten in Generation $t$ |
| $a_i(t)$ | Alter der Variante $i$: Generationen ohne Unterbrechung |
| $c_i(t)$ | Exemplare der Variante $i$ |
| $a_0 = k$ | Altersgrenze aus dem Schatten |
| $p$ | Häufigkeitsgrenze aus dem Schatten |
| $T$ | Fenster: Generationen 1.001 bis 2.000 |

**Modell (Wright-Fisher).** Jedes Kind wählt seinen Elternteil mit Wahrscheinlichkeit $f_j / \\sum_\\ell f_\\ell$ und wird mit Wahrscheinlichkeit
0,1 an einer Stelle geändert. Treppe: $f_j = 1{,}1^{\\,\\text{Stufe}_j - \\max \\text{Stufe}}$. Ziel: $f_j = 1{,}1^{\\,\\text{Treffer}_j}$.
Schatten: $f_j = 1$.

**Gl. 3 (lange überleben)**

$$A_3 = \\frac{1}{|T|}\\sum_{t \\in T} \\frac{1}{D(t)} \\sum_{i:\\,a_i(t) = a_0} a_i(t)$$

Gezählt wird nur, was nach dem Start entstanden ist.

**Gl. 6 (jung schon häufig)**

$$A_6 = \\frac{1}{|T|}\\sum_{t \\in T} \\#\\{\\, i : a_i(t) < k \\text{ und } c_i(t) > p \\,\\}$$

**Schwellen.** Aus 100 eigenen Schattenläufen: $a_0 - 1$ ist das kleinste Alter, das höchstens der Anteil $X$ der Varianten überschreitet; $p$ die
kleinste Exemplarzahl, die höchstens der Anteil $X$ überschreitet, solange die Variante jünger als $k$ ist.
"""
    )
    st.markdown("| Schwelle | Treppe: $a_0 = k$, $p$ | Ziel: $a_0 = k$, $p$ |\n|---|---|---|\n" + "\n".join(
        f"| {C.STUFEN_NAMEN[s]} | {ev.schwelle('treppe', s)[0]}, {ev.schwelle('treppe', s)[1]} | {ev.schwelle('ziel', s)[0]}, {ev.schwelle('ziel', s)[1]} |"
        for s in M.STUFEN))
    st.markdown("**Fachteil**")
    roh = {w: ev.daten()["laeufe"][w] for w in ev.WELTEN}
    ueber = {w: [sum(r["welt"]["zahl"][j] > r["schatten"]["zahl"][j] for r in roh[w]) for j in range(len(M.STUFEN))] for w in ev.WELTEN}
    st.markdown(
        "**Ohne Teilen durch die Vielfalt.** Zählt man nur, wie viele Varianten die Altersgrenze erreichen, liegt die Treppe bei 5 %, 1 % und "
        f"0,1 % in {ueber['treppe'][0]}, {ueber['treppe'][1]} und {ueber['treppe'][2]} Läufen über ihrem Schatten, das wandernde Ziel in "
        f"{ueber['ziel'][0]}, {ueber['ziel'][1]} und {ueber['ziel'][2]}. Bei 1 % liegt das Ziel also ohne das Teilen nur in {ueber['ziel'][1]} "
        f"statt {ev.zaehlung('lang', '1%').ziel} Läufen über seinem Schatten."
    )
    reihe = ev.fensterreihe(stufe)
    zeilen = ["| Fensterlänge ab Generation 1.001 | " + " | ".join(tausend(w) for w in M.FENSTER) + " |", "|---" * (len(M.FENSTER) + 1) + "|"]
    for welt in ev.WELTEN:
        for seite, name in ((0, C.WELT_NAMEN[welt]), (1, "Schatten dazu")):
            zeilen.append(f"| {name} | " + " | ".join(dez(v, 2) for v in reihe[welt][seite]) + " |")
    st.markdown(f"**Fensterlänge** (Gl. 6, Schwelle {C.STUFEN_NAMEN[stufe]}, Median über 100 Läufe):\n\n" + "\n".join(zeilen))
    st.markdown(
        """
**Quellen**

* M. A. Bedau, E. Snyder, N. H. Packard: *A Classification of Long-Term Evolutionary Dynamics.* Artificial Life VI, MIT Press, 1998.
  Dort sind die Aktivitätsstatistik und der Vergleich mit dem neutralen Schatten beschrieben (eingeführt in früheren Arbeiten).
* C. C. Maley: [*Four Steps Toward Open-Ended Evolution.*](https://gpbib.pmacs.upenn.edu/gecco1999/AA-049.pdf) GECCO 1999.
  Maley schreibt, dass das Altersmaß Anpassung verfehlen kann, wenn die Auslese Varianten nicht lange erhält, und schlägt Gl. 6 vor.
"""
    )

st.markdown("---")
st.caption(
    "Verwandt: [Novelty Search](https://sebastianhanisch-novelty-search-demo.streamlit.app/), "
    "[POET](https://sebastianhanisch-poet-demo.streamlit.app/), "
    "[Genetischer Algorithmus](https://sebastianhanisch-genetic-algorithm-demo.streamlit.app/)."
)
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
