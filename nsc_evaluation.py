"""Daten lesen, Zählungen und Urteile (reine Funktionen: (Art, Text))."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import nsc_constants as C
import nsc_masse as M
import nsc_welt as W

DATEI = Path(__file__).resolve().parent / "daten" / "nsc_daten.json"
WELTEN = ("treppe", "ziel")


@dataclass(frozen=True)
class Settings:
    mass: str = C.DEFAULT_MASS          # "jung" (Gl. 6) oder "lang" (Gl. 3)
    stufe: str = C.DEFAULT_STUFE        # "5%", "1%", "0,1%"
    lauf: int = C.DEFAULT_LAUF          # 1 bis 100


@lru_cache(maxsize=1)
def daten() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


def schwelle(welt: str, stufe: str) -> tuple[int, int]:
    """(a0 = k, p) der Welt bei dieser Stufe."""
    a0, p = daten()["schwellen"][welt][stufe]
    return a0, p


def werte(welt: str, mass: str, stufe: str) -> list[tuple[float, float]]:
    """Je Lauf (Wert der Welt, Wert des Schattens)."""
    j, name = M.STUFEN.index(stufe), C.MASSE[mass]
    return [(r["welt"][name][j], r["schatten"][name][j]) for r in daten()["laeufe"][welt]]


def differenzen(welt: str, mass: str, stufe: str) -> list[float]:
    return [w - s for w, s in werte(welt, mass, stufe)]


@dataclass(frozen=True)
class Zaehlung:
    treppe: int             # Läufe, in denen die Treppe über ihrem Schatten liegt
    ziel: int
    nur_treppe: int
    nur_ziel: int
    beide: int
    keine: int
    ziel_hoeher: int        # Läufe, in denen das Ziel weiter über seinem Schatten liegt als die Treppe über ihrem


def zaehlung(mass: str, stufe: str) -> Zaehlung:
    t, z = werte("treppe", mass, stufe), werte("ziel", mass, stufe)
    ueber_t = [w > s for w, s in t]
    ueber_z = [w > s for w, s in z]
    paare = list(zip(ueber_t, ueber_z))
    return Zaehlung(sum(ueber_t), sum(ueber_z), paare.count((True, False)), paare.count((False, True)), paare.count((True, True)),
                    paare.count((False, False)), sum(b[0] - b[1] > a[0] - a[1] for a, b in zip(t, z)))


def fall(welt_ueber: bool, ziel_ueber: bool) -> str:
    if welt_ueber and ziel_ueber:
        return "beide"
    if welt_ueber:
        return "treppe"
    return "ziel" if ziel_ueber else "keine"


FALL_ART = {"treppe": "success", "ziel": "error", "beide": "warning", "keine": "info"}
FALL_SATZ = {
    "treppe": "**Das Maß meldet hier nur die Welt, die vorankommt.**",
    "ziel": "**Das Maß zeigt hier auf die Welt, die nur nachläuft.**",
    "beide": "**Das Maß meldet beide Welten; welche vorankommt, sagt es nicht.**",
    "keine": "**Das Maß meldet in keiner Welt mehr als ohne Auslese, obwohl in beiden ausgelesen wird.**",
}
ZAEHL_SATZ = {
    "treppe": "So ist es in {n} von 100 Läufen.",
    "ziel": "So ist es in {n} von 100 Läufen.",
    "beide": "Beide liegen in {n} von 100 Läufen über ihrem Schatten.",
    "keine": "So ist es in {n} von 100 Läufen.",
}


def verdict_lauf(mass: str, stufe: str, lauf: int) -> tuple[str, str]:
    """Urteil zum gewählten Lauf, mit der Zahl der Läufe, in denen dasselbe Bild entsteht."""
    t_w, t_s = werte("treppe", mass, stufe)[lauf - 1]
    z_w, z_s = werte("ziel", mass, stufe)[lauf - 1]
    art = fall(t_w > t_s, z_w > z_s)
    zahl = zaehlung(mass, stufe)
    n = {"treppe": zahl.nur_treppe, "ziel": zahl.nur_ziel, "beide": zahl.beide, "keine": zahl.keine}[art]
    text = f"{FALL_SATZ[art]} {ZAEHL_SATZ[art].format(n=n)}"
    if art == "beide" and z_w - z_s > t_w - t_s:
        abstand_z, abstand_t = zahl_paar(z_w - z_s, t_w - t_s)
        text += f" In diesem Lauf liegt das Nachlaufen sogar weiter über seinem Schatten ({abstand_z} gegen {abstand_t})."
    return FALL_ART[art], text


def zahl_text(x: float) -> str:
    """Zwei gültige Stellen mehr als nötig wären Schein: unter 0,1 drei Nachkommastellen, sonst zwei bzw. eine."""
    if x == 0:
        return "0"
    stellen = 3 if abs(x) < 0.1 else 2 if abs(x) < 10 else 1
    text = f"{x:.{stellen}f}"
    if float(text) == 0:
        text = f"{x:.4f}"
    return text.replace(".", ",").replace("-", "−")


def zahl_paar(a: float, b: float) -> tuple[str, str]:
    """Zwei Werte, die nebeneinander stehen: sind sie verschieden, dann auch ihre Texte."""
    ta, tb = zahl_text(a), zahl_text(b)
    stellen = 3
    while a != b and ta == tb and stellen < 12:
        ta, tb = (f"{x:.{stellen}f}".replace(".", ",").replace("-", "−") for x in (a, b))
        stellen += 1
    return ta, tb


def ohne_auslese(mass: str, stufe: str) -> tuple[int, int]:
    """(Treppe, Ziel): in wie vielen von 100 Läufen liegt ein Schatten über einem zweiten Schatten, also ganz ohne Auslese."""
    j, name = M.STUFEN.index(stufe), C.MASSE[mass]
    return tuple(daten()["ohne_auslese"][welt][name][j] for welt in WELTEN)


@dataclass(frozen=True)
class Verlaeufe:
    """Fortschritt je Generation im gewählten Lauf: Welt und Schatten."""

    welt: list[int]
    schatten: list[int]


def fortschrittskurve(welt: str, lauf: int, p: W.Parameter = W.HAUPT) -> Verlaeufe:
    """Rechnet Welt und Schatten des Laufs neu (dieselben Seeds wie in der Datendatei)."""
    seed = lauf - 1
    ziele = W.zielfolge(seed, p) if welt == "ziel" else None
    a = [stand for _, _, stand in W.lauf(welt, seed, p)]
    b = [stand for _, _, stand in W.lauf(welt + "_schatten", C.SCHATTEN_SEED + seed, p, ziele)]
    return Verlaeufe(a, b)


def kennzahl(welt: str, lauf: int, ab: int = M.AB) -> str:
    """Eine Zeile unter der Kurve."""
    r = daten()["laeufe"][welt][lauf - 1]["welt"]
    if welt == "treppe":
        return f"+{r['zuwachs']} Stufen ab Generation {ab_text(ab)}"
    if r["decke_ab"] is not None and r["decke_ab"] < ab:
        return f"Alle 32 erreicht in Generation {ab_text(r['decke_ab'] + 1)}, mehr geht nicht"
    return f"+{r['zuwachs']} Treffer über den Höchststand ab Generation {ab_text(ab)}"


def ab_text(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def median(xs) -> float:
    s = sorted(xs)
    m = len(s) // 2
    return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2


def fortschritt_mediane(welt: str) -> dict:
    """Mediane über die 100 Läufe: Stand bei Generation 200 und am Ende, Zuwachs ab Generation 1000; für Welt und Schatten."""
    aus = {}
    for seite in ("welt", "schatten"):
        lr = [r[seite] for r in daten()["laeufe"][welt]]
        aus[seite] = {k: median([x[k] for x in lr]) for k in ("bei200", "ende", "zuwachs")}
        aus[seite]["zuwachs_min"] = min(x["zuwachs"] for x in lr)
        aus[seite]["zuwachs_max"] = max(x["zuwachs"] for x in lr)
    return aus


def fensterreihe(stufe: str) -> dict:
    """Gl. 6 je Fensterlänge: {Welt: ([Median Welt], [Median Schatten])}."""
    aus = {}
    for welt in WELTEN:
        lr = daten()["laeufe"][welt]
        aus[welt] = tuple([median([r[seite]["fenster"][stufe][i] for r in lr]) for i in range(len(M.FENSTER))] for seite in ("welt", "schatten"))
    return aus


def gegenproben(mass: str, stufe: str) -> list[dict]:
    """Je andere Einstellung: Läufe über dem Schatten (Treppe, Ziel); None, wo die Welt von der Änderung nicht betroffen ist."""
    j, name = M.STUFEN.index(stufe), C.MASSE[mass]
    aus = []
    for einstellung, welten in daten()["gegenproben"].items():
        aus.append({"einstellung": einstellung, **{w: (welten[w][name][j] if w in welten else None) for w in WELTEN}})
    return aus
