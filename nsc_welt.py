"""Die zwei Welten und ihre Schatten: Wright-Fisher-Populationen mit SplitMix64 (nur numpy).

Eine Population hat n Lebewesen. Jede Generation ziehen alle Kinder ihre Eltern (mit Zurücklegen, nach Gewicht), jedes Kind wird mit
Wahrscheinlichkeit u an einer Stelle geändert. Das Erbgut steckt in einer 64-Bit-Zahl; „Genotyp“ heißt: diese Zahl.

* „treppe“: Die oberen 32 Bit zählen die Stufe. Gewicht (1+s)^(Stufe - höchste Stufe). Eine von 33 Änderungen hebt die Stufe, sonst kippt
  eines der unteren 32 Bit (ohne Wirkung auf das Gewicht).
* „ziel“: Ein Zielmuster aus `bits` Bit; alle `wechsel` Generationen kippt eines davon. Gewicht (1+s)^Treffer.
* „treppe_schatten“, „ziel_schatten“: dieselbe Änderungsregel, aber alle Eltern gleich wahrscheinlich.

Die Gewichte kommen aus Tabellen, die durch wiederholtes Multiplizieren entstehen (kein `**`), damit die Ergebnisse nicht an der
Mathebibliothek der Plattform hängen.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

GAMMA = 0x9E3779B97F4A7C15
MASKE = (1 << 64) - 1
# Zufallsstrom je Welt: dieselbe Zahl wie in der Vormessung, damit deren Läufe nachrechenbar bleiben.
STROM = {"ziel_schatten": 0, "ziel": 2, "treppe": 4, "treppe_schatten": 5}
TREPPE_BITS = 32          # neutrale Bits der Treppe
STUFEN_TABELLE = 512      # so große Stufenabstände deckt die Gewichtstabelle ab


@dataclass(frozen=True)
class Parameter:
    n: int = 200
    u: float = 0.1
    s: float = 0.1
    bits: int = 32
    t: int = 2000
    wechsel: int = 20


HAUPT = Parameter()


def mix(z: np.ndarray) -> np.ndarray:
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


class Zufall:
    """Gleichverteilte Zahlen in [0, 1): die ersten 53 Bit von SplitMix64."""

    def __init__(self, seed: int):
        self.stand = seed & MASKE

    def __call__(self, n: int) -> np.ndarray:
        schritte = np.arange(1, n + 1, dtype=np.uint64) * np.uint64(GAMMA)
        werte = mix(np.uint64(self.stand) + schritte)
        self.ueberspringen(n)
        return (werte >> np.uint64(11)).astype(np.float64) * 2.0 ** -53

    def ueberspringen(self, n: int) -> None:
        self.stand = (self.stand + n * GAMMA) & MASKE


def strom(welt: str, seed: int) -> Zufall:
    return Zufall(seed * 1_000_003 + STROM[welt])


def potenzen(faktor: float, anzahl: int) -> np.ndarray:
    """1, f, f², … durch wiederholtes Multiplizieren."""
    return np.multiply.accumulate(np.concatenate(([1.0], np.full(anzahl - 1, faktor))))


def startziel(bits: int) -> int:
    return (1 << bits) - 1


def zielfolge(seed: int, p: Parameter = HAUPT) -> list[int]:
    """Das Ziel je Generation im Lauf „ziel“ mit diesem Seed (dieselben Zufallszahlen wie dort)."""
    z = strom("ziel", seed)
    ziel, aus = startziel(p.bits), []
    for g in range(p.t):
        if g and g % p.wechsel == 0:
            ziel ^= 1 << int(z(1)[0] * p.bits)
        z.ueberspringen(3 * p.n)
        aus.append(ziel)
    return aus


def lauf(welt: str, seed: int, p: Parameter = HAUPT, ziele: list[int] | None = None):
    """Liefert je Generation (verschiedene Genotypen aufsteigend, ihre Anzahl, Fortschritt).

    Fortschritt: höchste Stufe (Treppe und ihr Schatten) bzw. Treffer des besten Lebewesens (Ziel). Der Schatten des Ziels zählt die Treffer
    gegen `ziele` (die Zielfolge eines Laufs „ziel“), ohne `ziele` steht dort 0."""
    z = strom(welt, seed)
    treppe = welt.startswith("treppe")
    auslese = welt in ("treppe", "ziel")
    pop = np.zeros(p.n, dtype=np.uint64)
    eins = np.uint64(1)
    ziel = np.uint64(startziel(p.bits))
    je_treffer = potenzen(1.0 + p.s, p.bits + 1)
    nachlass = potenzen(1.0 / (1.0 + p.s), STUFEN_TABELLE)
    for g in range(p.t):
        if welt == "ziel" and g and g % p.wechsel == 0:
            ziel ^= eins << np.uint64(int(z(1)[0] * p.bits))
        r = z(3 * p.n)
        if not auslese:
            eltern = (r[:p.n] * p.n).astype(np.int64)
        else:
            if treppe:
                stufe = (pop >> np.uint64(32)).astype(np.int64)
                gewicht = nachlass[np.minimum(stufe.max() - stufe, STUFEN_TABELLE - 1)]
            else:
                gewicht = je_treffer[p.bits - np.bitwise_count(pop ^ ziel).astype(np.int64)]
            summe = np.cumsum(gewicht)
            eltern = np.searchsorted(summe, r[:p.n] * summe[-1], side="right")
        pop = pop[eltern]
        andert = r[p.n:2 * p.n] < p.u
        if treppe:
            ort = (r[2 * p.n:] * (TREPPE_BITS + 1)).astype(np.uint64)
            pop[andert & (ort == TREPPE_BITS)] += eins << np.uint64(32)
            neutral = andert & (ort < TREPPE_BITS)
            pop[neutral] ^= eins << ort[neutral]
        else:
            ort = (r[2 * p.n:] * p.bits).astype(np.uint64)
            pop[andert] ^= eins << ort[andert]
        arten, zahl = np.unique(pop, return_counts=True)
        if treppe:
            stand = int(arten[-1] >> np.uint64(32))
        else:
            gegen = ziel if welt == "ziel" else (np.uint64(ziele[g]) if ziele is not None else None)
            stand = 0 if gegen is None else p.bits - int(np.bitwise_count(arten ^ gegen).min())
        yield arten, zahl, stand
