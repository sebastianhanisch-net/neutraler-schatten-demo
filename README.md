# Merkt das Maß den Fortschritt? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-neutraler-schatten-demo.streamlit.app/)**

Zwei Welten, in beiden wirkt Auslese. In der **endlosen Treppe** gibt es immer eine nächste Stufe. Beim **wandernden Ziel** jagen die Lebewesen einem Muster
nach, das sich laufend verschiebt, und stoßen an ihre Decke. Ein Messgerät aus der Forschung zur offenen Evolution zählt **Varianten** (Lebewesen mit gleichem
Erbgut) und vergleicht mit einem **Schatten**: derselbe Aufbau, nur werden die Eltern ausgelost. **Findet es die Welt, die vorankommt?**

Verwandt: [Novelty Search](https://github.com/sebastianhanisch-net/novelty-search-demo),
[POET](https://github.com/sebastianhanisch-net/poet-demo), [Genetischer Algorithmus](https://github.com/sebastianhanisch-net/genetic-algorithm-demo).

## Merksatz

> **An der Haupteinstellung dieser Demo:** Ob ein Maß die Welt findet, die auf Dauer vorankommt, hängt daran, wo man seine Schwelle setzt. Maleys Ersatzmaß
> („jung schon häufig“) findet sie bei der 5-%-Schwelle in 98 von 100 Läufen und meldet bei 1 % und 0,1 % in allen Läufen beide Welten. Das ältere Maß
> („lange überleben“) zeigt bei 1 % in 65 und bei 0,1 % in 97 von 100 Läufen allein auf die nachlaufende. Bei 1 % verschwindet das, wenn man nicht durch
> die Zahl der Varianten teilt.

Dass das ältere Maß Anpassung verfehlen kann, wenn die Auslese Varianten nicht lange erhält, schreibt Maley (1999) selbst; das Ersatzmaß ist Maleys Vorschlag.

## Modell

Wright-Fisher: 200 Lebewesen, 2.000 Generationen. Jedes Kind zieht seinen Elternteil mit Zurücklegen nach Gewicht und wird mit Wahrscheinlichkeit 0,1 an einer
Stelle geändert. Start: alle gleich. Zufall: SplitMix64.

| Welt | Gewicht eines Elternteils | Änderung | Fortschritt |
|---|---|---|---|
| Endlose Treppe | 1,1^(Stufe − höchste Stufe) | 1 von 33 hebt die Stufe, sonst kippt 1 von 32 Bit | höchste vorhandene Stufe |
| Wanderndes Ziel | 1,1^Treffer; alle 20 Generationen kippt ein Zielbit | 1 von 32 Bit | Treffer des besten Lebewesens (von 32) |
| Schatten je Welt | alle gleich | wie die Welt | Treppe: höchste Stufe; Ziel: Treffer gegen das Ziel desselben Laufs |

| Maß | zählt je Generation, gemittelt über die Generationen 1.001 bis 2.000 |
|---|---|
| Lange überleben (Maley, Gl. 3) | die Varianten, die gerade das Alter a0 erreichen: a0 je Variante, geteilt durch die Zahl der Varianten |
| Jung schon häufig (Maley, Gl. 6) | die Varianten, die jünger als k sind und mehr als p Exemplare haben |

**Schwelle „X %“:** a0 = k ist das erste Alter jenseits dessen, was höchstens X % der Varianten im Schatten überschreiten; p ist die Exemplarzahl, die höchstens
X % überschreiten, solange sie jünger als k sind. Bestimmt aus 100 eigenen Schattenläufen (Seeds 1000 bis 1099, Geburten in Generation 201 bis 1.500).

| Schwelle | Treppe: a0 = k, p | Ziel: a0 = k, p |
|---|---|---|
| 5 % | 16, 7 | 16, 7 |
| 1 % | 30, 13 | 31, 13 |
| 0,1 % | 53, 23 | 53, 23 |

Lauf *i* (1 bis 100) nutzt den Zufalls-Seed *i* − 1, sein Schatten 2000 + *i* − 1.

## Befunde (gemessen, 100 Läufe)

Läufe, in denen die Welt über ihrem Schatten liegt:

| Maß, Schwelle | Treppe | Ziel | nur Treppe | nur Ziel | beide | keine |
|---|---|---|---|---|---|---|
| Lange überleben, 5 % | 32 | 0 | 32 | 0 | 0 | 68 |
| Lange überleben, 1 % | 11 | 73 | 3 | 65 | 8 | 24 |
| Lange überleben, 0,1 % | 3 | 100 | 0 | 97 | 3 | 0 |
| Jung schon häufig, 5 % | 98 | 0 | 98 | 0 | 0 | 2 |
| Jung schon häufig, 1 % | 100 | 100 | 0 | 0 | 100 | 0 |
| Jung schon häufig, 0,1 % | 100 | 100 | 0 | 0 | 100 | 0 |

Bei „jung schon häufig, 1 %“ liegt das wandernde Ziel in 98 von 100 Läufen weiter über seinem Schatten als die Treppe über ihrem.

**Ganz ohne Auslese** (ein Schatten gegen einen zweiten mit anderem Zufalls-Seed, 3000 + *i* − 1) liegt der erste in so vielen von 100 Läufen höher.
Daran sind die Zahlen oben zu messen:

| Maß, Schwelle | Treppe | Ziel |
|---|---|---|
| Lange überleben, 5 % | 57 | 48 |
| Lange überleben, 1 % | 52 | 37 |
| Lange überleben, 0,1 % | 42 | 50 |
| Jung schon häufig, 5 % | 49 | 50 |
| Jung schon häufig, 1 % | 56 | 42 |
| Jung schon häufig, 0,1 % | 59 | 52 |

| Fortschritt, Median | Generation 200 | Ende | neuer Höchststand ab Generation 1.000 (kleinster bis größter) |
|---|---|---|---|
| Treppe (Stufe) | 8 | 74 | 37 (30 bis 45) |
| ihr Schatten | 2 | 7 | 3 (0 bis 7) |
| Wanderndes Ziel (Treffer) | 30 | 31 | 0 (in keinem Lauf) |
| sein Schatten | 19 | 21 | 1 (0 bis 6) |

Das wandernde Ziel erreicht 32 Treffer in allen 100 Läufen, erstmals zwischen Generation 145 und 830. Anfangs kommen seine Treffer schnell; danach
kann es keinen neuen Höchststand mehr geben.

**Ohne Teilen durch die Vielfalt** (nur zählen, wie viele Varianten das Alter a0 erreichen) liegt die Treppe bei 5 %, 1 % und 0,1 % in 14, 6 und 3 Läufen über
ihrem Schatten, das Ziel in 0, 4 und 100. Bei 1 % liegt das Ziel also ohne das Teilen nur in 4 statt 73 Läufen über seinem
Schatten.

### Andere Einstellungen

Läufe von 100 über dem Schatten, Treppe / Ziel; die Schwellen sind je Einstellung neu aus dem Schatten bestimmt. 8 und 64 Bit und der Zielwechsel
betreffen nur das Ziel.

| Einstellung | Jung schon häufig, 5 % | Jung schon häufig, 1 % | Lange überleben, 1 % |
|---|---|---|---|
| wie oben | 98 / 0 | 100 / 100 | 11 / 73 |
| 100 Lebewesen | 84 / 2 | 93 / 100 | 22 / 86 |
| 400 Lebewesen | 99 / 0 | 100 / 100 | 1 / 96 |
| Änderungsrate 0,02 | 86 / 16 | 100 / 100 | 12 / 13 |
| Änderungsrate 0,5 | 88 / 98 | 90 / 100 | 35 / 100 |
| Vorteil 0,05 | 74 / 4 | 87 / 100 | 31 / 72 |
| Vorteil 0,3 | 100 / 0 | 100 / 100 | 0 / 1 |
| 8 Bit | – / 0 | – / 100 | – / 100 |
| 64 Bit | – / 0 | – / 100 | – / 18 |
| Zielwechsel alle 5 | – / 99 | – / 100 | – / 50 |
| Zielwechsel alle 100 | – / 0 | – / 36 | – / 68 |

* **Jung schon häufig, 5 %:** Die Treppe liegt in 74 bis 100 Läufen über ihrem Schatten, das Ziel in höchstens 16, außer bei Änderungsrate 0,5 (98) und
  Zielwechsel alle 5 (99). Dort trennt auch die 5-%-Schwelle nicht.
* **Jung schon häufig, 1 %:** Das Ziel wird in allen Einstellungen in 100 Läufen gemeldet, außer beim Zielwechsel alle 100 (36).
* **Lange überleben, 1 %:** Das Ziel liegt in 5 von 7 Einstellungen mit beiden Welten deutlich öfter über dem Schatten als die Treppe, nicht bei
  Änderungsrate 0,02 (13 gegen 12) und Vorteil 0,3 (1 gegen 0).

## Ehrliche Grenzen

* **Die Schwelle entscheidet.** Die Quellen setzen die Altersschwelle dort, wo sich die Altersverteilungen von Welt und Schatten schneiden; hier sind es feste
  Anteile.
* Maleys Ersatzmaß ist ein Vorschlag, den Maley in diesem Aufsatz nicht gemessen hat. k und p sollen aus dem Vergleich mit dem Schatten kommen; die genaue
  Regel ist hier selbst gewählt.
* Welche Welt vorankommen kann, ist per Bauart festgelegt; beim Ziel ist nach 32 Treffern Schluss.
* Gezählt werden ganze Erbgute, nicht einzelne Gene. Was mit Genen herauskäme, zeigt diese Demo nicht.
* Ein einzelner Lauf entscheidet wenig: Auch von zwei Läufen ganz ohne Auslese liegt der erste in 37 bis 59 von 100 Fällen höher (Tabelle oben).
* Änderungen kippen Bits, eine verschwundene Variante kann wiederkommen und zählt dann neu.
* Kein Urteil über andere Modelle oder die Biosphäre; „Vorankommen“ heißt hier nur Stufe oder Treffer.

## Verifikation

* `tests/test_oracle_neutraler_schatten.py`: Kern gegen eine zweite Fassung in reinem Python (bitgleich, alle vier Welten); die Wahrscheinlichkeit zweier
  gleicher Lebewesen ohne Auslese gegen eine exakte Kette; beide Maße und die Lebensdauern gegen eine schlichte Schleife auf je 300 Zufallsfolgen.
* `tests/test_hand.py`: das Handbeispiel aus der App.
* `tests/test_claims.py`: die Zahlen dieser README aus der Datendatei; Schwellen, der Vergleich ohne Auslese und fünf Läufe je Welt neu gerechnet. Die Zahlen der anderen Einstellungen
  stehen in der Datei und werden von `nsc_erzeugen.py` erzeugt, nicht im Test nachgerechnet.
* `tests/test_verdicts.py`: alle 600 Urteile (100 Läufe × 2 Maße × 3 Schwellen).
* Oberfläche: Presets, Adresszeile, Ränder der Regler, Hervorhebung, Footer, Laufzeit-Importe.

## Dateien

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `nsc_welt.py` | die zwei Welten und ihre Schatten (nur numpy, SplitMix64) |
| `nsc_masse.py` | Alter und Häufigkeit je Variante, die Maße, die Schwellen |
| `nsc_evaluation.py` | Zählungen und Urteile |
| `nsc_visualization.py` | Fortschrittskurven und Punktebild |
| `nsc_erzeugen.py` | erzeugt `daten/nsc_daten.json` |
| `nsc_constants.py`, `nsc_presets.py`, `nsc_layout.py` | Einstellungen, Adresszeile und Schnellstart, fester Kopf |
| `modul_frisch.py` | lädt geänderte Module nach einem Update neu |

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py
```

Daten neu erzeugen (einige Minuten, mehrere Kerne):

```bash
python nsc_erzeugen.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -q
```

Die Zahlenprüfung rechnet die Schwellen aus 200 Schattenläufen nach und dauert deshalb einige Minuten.

## Quellen

* M. A. Bedau, E. Snyder, N. H. Packard: *A Classification of Long-Term Evolutionary Dynamics.* Artificial Life VI, MIT Press, 1998.
* C. C. Maley: [*Four Steps Toward Open-Ended Evolution.*](https://gpbib.pmacs.upenn.edu/gecco1999/AA-049.pdf) GECCO 1999.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
