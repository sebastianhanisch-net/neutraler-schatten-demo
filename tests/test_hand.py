"""Das Handbeispiel aus „✋ Von Hand“: vier Lebewesen, fünf Generationen, „alt“ ab 3, „häufig“ ab 2 Exemplaren."""

from collections import Counter

import numpy as np

import nsc_masse as M

GENERATIONEN = ["AAAB", "AABB", "ACBB", "CCBB", "CCCD"]


def verlauf():
    def gen():
        for pop in GENERATIONEN:
            zahl = Counter(pop)
            arten = sorted(zahl)
            yield np.array([ord(a) for a in arten], dtype=np.uint64), np.array([zahl[a] for a in arten]), 0

    return M.verlauf_aus(gen())


def test_gl3_zaehlt_nur_c_in_der_fuenften_generation():
    assert M.gl3(verlauf(), 3, ab=0) * len(GENERATIONEN) == 1.5      # Alter 3, geteilt durch die 2 Varianten dieser Generation


def test_gl6_je_generation():
    v = verlauf()
    assert [M.gl6(v, 3, 1, ab=g, bis=g + 1) for g in range(5)] == [1, 2, 0, 1, 0]
    assert M.gl6(v, 3, 1, ab=0) * len(GENERATIONEN) == 4


def test_wiederkehr_ist_ein_neues_leben():
    folge = [["A"], ["B"], ["A"], ["A"]]

    def gen():
        for pop in folge:
            yield np.array([ord(pop[0])], dtype=np.uint64), np.array([1]), 0

    v = M.verlauf_aus(gen())
    assert v.alter.tolist() == [1, 1, 1, 2]
    geburt, dauer = M.je_leben(v)
    assert sorted(zip(geburt.tolist(), dauer.tolist())) == [(0, 1), (1, 1), (2, 2)]
