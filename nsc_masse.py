"""Die Maße: aus dem Verlauf eines Laufs (wer lebt wann, wie alt, wie oft) die Werte je Schwelle.

* Gl. 3 („Varianten, die lange überleben“; Maley 1999): je Generation die Genotypen, die gerade das Alter a0 erreichen, a0 je Genotyp, geteilt
  durch die Zahl der Genotypen; gemittelt über das Fenster.
* Gl. 6 („Varianten, die jung schon häufig sind“; Maley 1999): je Generation die Genotypen, die jünger als k sind und mehr als p Exemplare
  haben; gemittelt über das Fenster.
* Zählung: Genotypen, die das Alter a0 erreichen, je 100 Generationen (ohne Teilen durch die Vielfalt).

Schwelle „X %“: a0 = k: höchstens X % der Genotypen im Schatten erreichen dieses Alter; p = Exemplarzahl, die höchstens X % übertreffen,
solange sie jünger als k sind.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

import nsc_welt as W

AB = 1000                                                   # das Fenster beginnt hier und endet mit dem Lauf
STUFEN = ("5%", "1%", "0,1%")
QUANTIL = {"5%": 0.95, "1%": 0.99, "0,1%": 0.999}
FENSTER = (50, 100, 500, 1000)                              # Fensterlängen ab AB, für Gl. 6
GEBURT_AB, GEBURT_VOR_ENDE = 200, 500                       # Schwellen nur aus Genotypen mit Geburt in [GEBURT_AB, t - GEBURT_VOR_ENDE)


@dataclass(frozen=True)
class Verlauf:
    """Je Vorkommen eines Genotyps in einer Generation: Generation, Nummer seines Lebens, Alter, Exemplare; dazu Vielfalt und Fortschritt je Generation."""

    gen: np.ndarray
    nr: np.ndarray
    alter: np.ndarray
    anzahl: np.ndarray
    vielfalt: np.ndarray
    stand: np.ndarray


def verlauf_aus(generationen) -> Verlauf:
    """`generationen`: je Generation (Genotypen aufsteigend als uint64, Anzahl, Fortschritt), wie `nsc_welt.lauf` sie liefert.
    Ein Genotyp, der verschwindet und wiederkommt, beginnt ein neues Leben mit Alter 1."""
    alt = np.zeros(0, dtype=np.uint64)
    alt_nr = alt_geburt = np.zeros(0, dtype=np.int64)
    zeilen, vielfalt, stand, leben = ([], [], [], []), [], [], 0
    for g, (arten, zahl, fortschritt) in enumerate(generationen):
        k = len(arten)
        da = np.zeros(k, dtype=bool)
        wo = np.zeros(k, dtype=np.int64)
        if len(alt):
            wo = np.minimum(np.searchsorted(alt, arten), len(alt) - 1)
            da = alt[wo] == arten
        nr = np.zeros(k, dtype=np.int64)
        geburt = np.full(k, g, dtype=np.int64)
        nr[da], geburt[da] = alt_nr[wo[da]], alt_geburt[wo[da]]
        neu = int(k - da.sum())
        nr[~da] = np.arange(leben, leben + neu)
        leben += neu
        for liste, wert in zip(zeilen, (np.full(k, g), nr, g - geburt + 1, zahl)):
            liste.append(wert)
        vielfalt.append(k)
        stand.append(fortschritt)
        alt, alt_nr, alt_geburt = arten, nr, geburt
    gen, nr, alter, anzahl = (np.concatenate(x).astype(np.int64) for x in zeilen)
    return Verlauf(gen, nr, alter, anzahl, np.array(vielfalt), np.array(stand))


def verlauf(welt: str, seed: int, p: W.Parameter = W.HAUPT, ziele=None) -> Verlauf:
    return verlauf_aus(W.lauf(welt, seed, p, ziele))


def gl3(v: Verlauf, a0: int, ab: int = AB) -> float:
    """Maley Gl. 3, Mittel über die Generationen ab `ab`. Was schon in Generation 0 da war, zählt nicht als neu."""
    trifft = (v.alter == a0) & (v.gen >= ab) & (v.gen - v.alter + 1 > 0)
    return math.fsum((a0 / v.vielfalt[v.gen[trifft]]).tolist()) / (len(v.vielfalt) - ab)


def zaehlung(v: Verlauf, a0: int, ab: int = AB) -> float:
    """Genotypen je 100 Generationen, die ab `ab` das Alter a0 erreichen."""
    trifft = (v.alter == a0) & (v.gen >= ab) & (v.gen - v.alter + 1 > 0)
    return int(trifft.sum()) * 100 / (len(v.vielfalt) - ab)


def gl6(v: Verlauf, k: int, p: int, ab: int = AB, bis: int | None = None) -> float:
    """Maley Gl. 6, Mittel über die Generationen [ab, bis)."""
    bis = len(v.vielfalt) if bis is None else bis
    trifft = (v.anzahl > p) & (v.alter < k) & (v.gen >= ab) & (v.gen < bis)
    return int(trifft.sum()) / (bis - ab)


def je_leben(v: Verlauf, k: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Je Leben eines Genotyps: (Geburtsgeneration, Lebensdauer) bzw. mit `k` (Geburtsgeneration, größte Exemplarzahl, solange jünger als k)."""
    anzahl_leben = int(v.nr.max()) + 1
    geburt = np.zeros(anzahl_leben, dtype=np.int64)
    geburt[v.nr] = v.gen - v.alter + 1
    wert = np.zeros(anzahl_leben, dtype=np.int64)
    if k is None:
        np.maximum.at(wert, v.nr, v.alter)
    else:
        jung = v.alter < k
        np.maximum.at(wert, v.nr[jung], v.anzahl[jung])
    return geburt, wert


def schwellen(schattenlaeufe: list[Verlauf], t: int = W.HAUPT.t) -> dict:
    """{Stufe: (a0 = k, p)} aus Läufen ohne Auslese."""
    def gebuendelt(k=None):
        teile = []
        for v in schattenlaeufe:
            geburt, wert = je_leben(v, k)
            teile.append(wert[(geburt >= GEBURT_AB) & (geburt < t - GEBURT_VOR_ENDE)])
        return np.concatenate(teile)

    dauern = gebuendelt()
    aus = {}
    for stufe, q in QUANTIL.items():
        a0 = int(np.quantile(dauern, q, method="higher")) + 1
        aus[stufe] = (a0, int(np.quantile(gebuendelt(a0), q, method="higher")))
    return aus


def kennwerte(v: Verlauf, grenzen: dict, ab: int = AB) -> dict:
    """Alle Werte eines Laufs: je Maß eine Liste in der Reihenfolge von STUFEN, für Gl. 6 dazu je Stufe die Fensterlängen."""
    t = len(v.vielfalt)
    return {
        "gl3": [gl3(v, grenzen[s][0], ab) for s in STUFEN],
        "gl6": [gl6(v, grenzen[s][0], grenzen[s][1], ab) for s in STUFEN],
        "zahl": [zaehlung(v, grenzen[s][0], ab) for s in STUFEN],
        "fenster": {s: [gl6(v, grenzen[s][0], grenzen[s][1], ab, ab + w) for w in FENSTER if ab + w <= t] for s in STUFEN},
    }


def fortschritt(stand: np.ndarray, bits: int | None = None, ab: int = AB) -> dict:
    """Kennzahlen der Fortschrittsreihe: Wert bei Generation 200 und am Ende, neuer Höchststand ab `ab`, erste Generation an der Decke."""
    rekord = np.maximum.accumulate(stand)
    decke = None
    if bits is not None and rekord[-1] >= bits:
        decke = int(np.argmax(rekord >= bits))
    return {"bei200": int(stand[min(199, len(stand) - 1)]), "ende": int(stand[-1]), "zuwachs": int(rekord[-1] - rekord[ab - 1]), "decke_ab": decke}
