"""Orakel: Kern und Maße gegen zweite Fassungen in reinem Python (anderer Rechenweg), dazu eine exakte Kette."""

import random
from bisect import bisect_right
from collections import Counter

import numpy as np
import pytest

import nsc_masse as M
import nsc_welt as W

MASKE = (1 << 64) - 1


class Langsam:
    """SplitMix64, Wert für Wert."""

    def __init__(self, seed):
        self.s = seed & MASKE

    def __call__(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASKE
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASKE
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASKE
        return ((z ^ (z >> 31)) >> 11) * 2.0 ** -53


def lauf_langsam(welt, seed, p, ziele=None):
    z = Langsam(seed * 1_000_003 + W.STROM[welt])
    pop, ziel = [0] * p.n, (1 << p.bits) - 1
    for g in range(p.t):
        if welt == "ziel" and g and g % p.wechsel == 0:
            ziel ^= 1 << int(z() * p.bits)
        if welt.endswith("schatten"):
            gewicht = None
        elif welt == "ziel":
            tafel = [1.0]
            for _ in range(p.bits):
                tafel.append(tafel[-1] * (1.0 + p.s))
            gewicht = [tafel[p.bits - bin(x ^ ziel).count("1")] for x in pop]
        else:
            hoch = max(x >> 32 for x in pop)
            tafel = [1.0]
            for _ in range(W.STUFEN_TABELLE - 1):
                tafel.append(tafel[-1] * (1.0 / (1.0 + p.s)))
            gewicht = [tafel[min(hoch - (x >> 32), W.STUFEN_TABELLE - 1)] for x in pop]
        r = [z() for _ in range(3 * p.n)]
        if gewicht is None:
            eltern = [int(a * p.n) for a in r[:p.n]]
        else:
            summe, bisher = [], 0.0
            for w in gewicht:
                bisher += w
                summe.append(bisher)
            eltern = [bisect_right(summe, a * bisher) for a in r[:p.n]]
        pop = [pop[i] for i in eltern]
        for i in range(p.n):
            if r[p.n + i] < p.u:
                if welt.startswith("treppe"):
                    ort = int(r[2 * p.n + i] * 33)
                    pop[i] = pop[i] + (1 << 32) if ort == 32 else pop[i] ^ (1 << ort)
                else:
                    pop[i] ^= 1 << int(r[2 * p.n + i] * p.bits)
        zahl = Counter(pop)
        arten = sorted(zahl)
        if welt.startswith("treppe"):
            stand = max(x >> 32 for x in arten)
        else:
            gegen = ziel if welt == "ziel" else (ziele[g] if ziele else None)
            stand = 0 if gegen is None else max(p.bits - bin(x ^ gegen).count("1") for x in arten)
        yield arten, [zahl[x] for x in arten], stand


def test_splitmix64_bekannter_wert():
    """Erster Wert zum Startzustand 0 laut Referenzfassung: 0xE220A8397B1DCDAF."""
    assert W.Zufall(0)(1)[0] == (0xE220A8397B1DCDAF >> 11) * 2.0 ** -53


@pytest.mark.parametrize("welt", list(W.STROM))
def test_zweite_fassung_bitgleich(welt):
    p = W.Parameter(n=40, t=120, wechsel=7)
    ziele = W.zielfolge(3, p) if welt == "ziel_schatten" else None
    for g, ((a, b, c), (x, y, z)) in enumerate(zip(W.lauf(welt, 7, p, ziele), lauf_langsam(welt, 7, p, ziele), strict=True)):
        assert (a.tolist(), b.tolist(), c) == (x, y, z), g


def test_zielfolge_ist_die_des_laufs():
    p = W.Parameter(n=20, t=200)
    ziele = W.zielfolge(5, p)
    stand_aus_folge = [p.bits - min(bin(int(x) ^ ziele[g]).count("1") for x in arten) for g, (arten, _, _) in enumerate(W.lauf("ziel", 5, p))]
    assert stand_aus_folge == [s for _, _, s in W.lauf("ziel", 5, p)]


def gleich_exakt(n, u, bits):
    """Wahrscheinlichkeit, dass zwei verschiedene Lebewesen ohne Auslese gleich sind: exakte Kette über ihren Hamming-Abstand."""
    d = np.arange(bits + 1)
    eins = np.diag(np.full(bits + 1, 1.0 - u))
    eins[d[:-1], d[:-1] + 1] = u * (bits - d[:-1]) / bits
    eins[d[1:], d[1:] - 1] = u * d[1:] / bits
    wahl = (1 - 1 / n) * np.eye(bits + 1)
    wahl[:, 0] += 1 / n                       # beide Kinder vom selben Elternteil
    schritt = wahl @ eins @ eins
    p = np.zeros(bits + 1)
    p[0] = 1.0
    for _ in range(5000):
        p = p @ schritt
    return float(p[0])


def test_schatten_trifft_die_exakte_wahrscheinlichkeit_gleicher_paare():
    p = W.Parameter(n=100, u=0.1, bits=64, t=1500)
    je_seed = []
    for seed in range(12):
        werte = [float((zahl * (zahl - 1)).sum()) / (p.n * (p.n - 1)) for g, (_, zahl, _) in enumerate(W.lauf("ziel_schatten", seed, p)) if g >= 500]
        je_seed.append(np.mean(werte))
    band = 4 * float(np.std(je_seed, ddof=1)) / np.sqrt(len(je_seed))
    assert abs(float(np.mean(je_seed)) - gleich_exakt(p.n, p.u, p.bits)) < band


# --- Maße gegen eine schlichte Schleife ----------------------------------------------------------------------------------------------------

def zufallsgeschichte(rng):
    """Kleine Folge von Populationen mit wenigen Genotypen, damit sie verschwinden und wiederkommen."""
    n, t, arten = rng.randint(2, 7), rng.randint(3, 25), rng.randint(2, 5)
    pop = [rng.randrange(arten) for _ in range(n)]
    aus = []
    for _ in range(t):
        aus.append(list(pop))
        pop = [rng.choice(pop) if rng.random() < 0.85 else rng.randrange(arten) for _ in range(n)]
    return aus


def als_generationen(geschichte):
    for pop in geschichte:
        zahl = Counter(pop)
        arten = sorted(zahl)
        yield np.array(arten, dtype=np.uint64), np.array([zahl[x] for x in arten]), 0


def naiv(geschichte, a0, k, p, ab):
    t = len(geschichte)
    gl3 = gl6 = zaehlung = 0.0
    for g in range(ab, t):
        zahl = Counter(geschichte[g])
        summe = 0
        for x, c in zahl.items():
            alter = 1
            while g - alter >= 0 and x in geschichte[g - alter]:
                alter += 1
            if alter == a0 and g - alter + 1 > 0:
                summe += alter
                zaehlung += 1
            gl6 += c > p and alter < k
        gl3 += summe / len(zahl)
    return gl3 / (t - ab), gl6 / (t - ab), zaehlung * 100 / (t - ab)


def test_masse_gegen_schlichte_schleife():
    rng = random.Random(1)
    for _ in range(300):
        geschichte = zufallsgeschichte(rng)
        a0, p = rng.randint(1, 5), rng.randint(0, 3)
        ab = rng.randrange(len(geschichte))
        v = M.verlauf_aus(als_generationen(geschichte))
        soll = naiv(geschichte, a0, a0, p, ab)
        assert (M.gl3(v, a0, ab), M.gl6(v, a0, p, ab), M.zaehlung(v, a0, ab)) == pytest.approx(soll, abs=1e-12)


def leben_naiv(geschichte, k):
    """Je Leben eines Genotyps: (Geburt, Dauer, größte Exemplarzahl, solange jünger als k)."""
    offen, fertig = {}, []
    for g, pop in enumerate(geschichte):
        zahl = Counter(pop)
        for x in [x for x in offen if x not in zahl]:
            fertig.append(offen.pop(x))
        for x, c in zahl.items():
            geburt, dauer, hoechst = offen.get(x, (g, 0, 0))
            dauer += 1
            offen[x] = (geburt, dauer, max(hoechst, c) if dauer < k else hoechst)
    return sorted(fertig + list(offen.values()))


def test_leben_je_genotyp_gegen_schlichte_schleife():
    rng = random.Random(2)
    for _ in range(300):
        geschichte = zufallsgeschichte(rng)
        k = rng.randint(1, 6)
        v = M.verlauf_aus(als_generationen(geschichte))
        geburt, dauer = M.je_leben(v)
        _, hoechst = M.je_leben(v, k)
        assert sorted(zip(geburt.tolist(), dauer.tolist(), hoechst.tolist())) == leben_naiv(geschichte, k)
