"""Erzeugt daten/nsc_daten.json: Schwellen, die Werte aller 100 Läufe und die Gegenproben in anderen Einstellungen.

    python nsc_erzeugen.py            (einige Minuten, nutzt mehrere Kerne)
    python nsc_erzeugen.py --kurz     (nur die Haupteinstellung)

Lauf i (1 bis 100): Welt mit Zufalls-Seed i - 1, ihr Schatten mit 2000 + i - 1. Schwellen aus 100 eigenen Schattenläufen (Seeds 1000 bis 1099).
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import nsc_constants as C
import nsc_masse as M
import nsc_welt as W

HIER = Path(__file__).resolve().parent
DATEI = HIER / "daten" / "nsc_daten.json"
ALLE = ("treppe", "ziel")


def eich_verlauf(auftrag):
    welt, seed, p = auftrag
    return M.verlauf(welt + "_schatten", seed, p)


def paar(auftrag):
    """Ein Lauf und sein Schatten: (Werte der Welt, Werte des Schattens)."""
    welt, lauf, p, grenzen = auftrag
    seed = lauf - 1
    ziele = W.zielfolge(seed, p) if welt == "ziel" else None
    aus = []
    for name, s, z in ((welt, seed, None), (welt + "_schatten", C.SCHATTEN_SEED + seed, ziele)):
        v = M.verlauf(name, s, p, z)
        aus.append({**M.kennwerte(v, grenzen), **M.fortschritt(v.stand, p.bits if welt == "ziel" else None)})
    return tuple(aus)


def leerlauf(auftrag):
    """Ein zweiter Schatten desselben Laufs (anderer Zufalls-Seed): der Vergleich ganz ohne Auslese."""
    welt, lauf, p, grenzen = auftrag
    return M.kennwerte(M.verlauf(welt + "_schatten", C.LEER_SEED + lauf - 1, p), grenzen)


def ohne_auslese(pool, daten: dict, p: W.Parameter = W.HAUPT) -> dict:
    aus = {}
    for welt, laeufe in daten["laeufe"].items():
        zweite = pool.map(leerlauf, [(welt, i, p, daten["schwellen"][welt]) for i in range(1, C.LAEUFE + 1)], chunksize=2)
        aus[welt] = zaehle([{"welt": a, "schatten": r["schatten"]} for a, r in zip(zweite, laeufe)])
    return aus


def einstellung(pool, p: W.Parameter, welten) -> dict:
    aus = {"schwellen": {}, "laeufe": {}}
    for welt in welten:
        eich = pool.map(eich_verlauf, [(welt, C.EICH_SEED + i, p) for i in range(C.LAEUFE)], chunksize=2)
        grenzen = M.schwellen(eich, p.t)
        del eich
        paare = pool.map(paar, [(welt, i, p, grenzen) for i in range(1, C.LAEUFE + 1)], chunksize=2)
        aus["schwellen"][welt] = grenzen
        aus["laeufe"][welt] = [{"welt": w, "schatten": s} for w, s in paare]
    return aus


def zaehle(laeufe: list[dict]) -> dict:
    """Je Maß und Stufe: in wie vielen Läufen liegt die Welt über ihrem Schatten."""
    return {mass: [sum(r["welt"][mass][j] > r["schatten"][mass][j] for r in laeufe) for j in range(len(M.STUFEN))] for mass in ("gl3", "gl6", "zahl")}


def main():
    kurz = "--kurz" in sys.argv
    with Pool(min(8, C.KERNE)) as pool:
        haupt = einstellung(pool, W.HAUPT, ALLE)
        daten = {"schwellen": haupt["schwellen"], "laeufe": haupt["laeufe"], "gegenproben": {}}
        print("Haupteinstellung:", {w: zaehle(x) for w, x in daten["laeufe"].items()}, flush=True)
        daten["ohne_auslese"] = ohne_auslese(pool, daten)
        print("Ohne Auslese:", daten["ohne_auslese"], flush=True)
        if not kurz:
            for name, (aenderung, welten) in C.GEGENPROBEN.items():
                e = einstellung(pool, replace(W.HAUPT, **aenderung), welten)
                daten["gegenproben"][name] = {w: zaehle(x) for w, x in e["laeufe"].items()}
                print(name, daten["gegenproben"][name], flush=True)
        elif DATEI.exists():
            daten["gegenproben"] = json.loads(DATEI.read_text(encoding="utf-8"))["gegenproben"]
    DATEI.parent.mkdir(exist_ok=True)
    DATEI.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    print("geschrieben:", DATEI.name, DATEI.stat().st_size, "Byte")


if __name__ == "__main__":
    main()
