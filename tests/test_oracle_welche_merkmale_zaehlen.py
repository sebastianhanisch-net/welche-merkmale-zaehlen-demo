"""Orakel: andere Rechenwege als die Φ-Formeln und die Regel „größtes Gewicht mal Spielraum“.

(1) Antwort je Person als lineares Programm (billigste Senkung unter die Schwelle).
(2) Anteile durch numerische Integration der Dichten.
(3) Schaden auf 200 000 Lieferungen mit SplitMix64-Ziehungen und eigener Antwortroutine.
(4) „alte Gewichte, neue Schwelle“ als Rechnung mit EINEM Merkmal und zwei Hälften mit Spielraum 0,8(1 + h) und 0,8(1 - h).
(5) Beste Regel über den vollen Kreis (auch negative Gewichte) nicht besser als die Suche über 0 bis 100 %."""

import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import linprog
from scipy.special import ndtr

import wmz_constants as C
import wmz_evaluation as ev
import wmz_model as M
from wmz_rng import SplitMix64


def lp_antwort(x, w, t, spielraeume):
    """Billigste Senkung: min Summe k_i·d_i mit w·(x - d) <= t, d >= 0, k_i = 1/Spielraum (nicht änderbar: d = 0). Geändert, wenn die Kosten höchstens 1 sind."""
    if x @ w < t:
        return False, False
    grenzen = [(0.0, None) if s > 0 else (0.0, 0.0) for s in spielraeume]
    kosten = [1.0 / s if s > 0 else 0.0 for s in spielraeume]
    loesung = linprog(kosten, A_ub=[[-w[0], -w[1]]], b_ub=[t - x @ w], bounds=grenzen, method="highs")
    geaendert = bool(loesung.success and loesung.fun <= 1.0 + 1e-9)
    return geaendert, not geaendert


def test_orakel_am_handbeispiel(mini):
    x, _, d = mini
    w = np.array([1.0, 1.0])
    antworten = [lp_antwort(np.array(xi), w, 5.5, di) for xi, di in zip(x, d)]
    assert [a for a, _ in antworten] == [False, False, True, False] and [g for _, g in antworten] == [False, False, False, True]


def test_antwort_gegen_lineares_programm_auf_zufaelligen_lieferungen():
    rng = SplitMix64(31)
    for _ in range(250):
        x = np.array([rng.normal() * 2, rng.normal() * 2])
        w = np.array([0.05 + rng.random(), 0.05 + rng.random()])
        d = np.array([[0.0 if rng.below(4) == 0 else 2.0 * rng.random(), 0.0 if rng.below(4) == 0 else 2.0 * rng.random()]])
        t = -1.0 + 3.0 * rng.random()
        aendert, geprueft = M.antwort(x[None, :], w, t, d)
        assert (bool(aendert[0]), bool(geprueft[0])) == lp_antwort(x, w, t, d[0]), (x, w, t, d)


def _integral(m, a, b):
    return quad(lambda z: math.exp(-0.5 * (z - m) ** 2) / math.sqrt(2 * math.pi), a, b, epsabs=1e-12)[0]


def test_anteile_gegen_numerische_integration():
    rng = SplitMix64(7)
    for _ in range(40):
        g = rng.random()
        w = M.richtung(g)
        mu = (0.5 + 2 * rng.random(), 0.5 + 2 * rng.random())
        d = ((2 * rng.random(), rng.random()), (rng.random(), 2 * rng.random()))
        p = 0.2 + 0.6 * rng.random()
        t = -1.0 + 3.0 * rng.random()
        a = w[0] * mu[0] + w[1] * mu[1]
        fp, fn = M.teile(t, w, mu, d, (p, 1 - p))
        r = [max(w[0] * d[i][0], w[1] * d[i][1]) for i in range(2)]
        assert fp == pytest.approx(p * _integral(0.0, t + r[0], 14) + (1 - p) * _integral(0.0, t + r[1], 14), abs=1e-10)
        assert fn == pytest.approx(p * _integral(a, -12, t + r[0]) + (1 - p) * _integral(a, -12, t + r[1]), abs=1e-10)


N = 200000


def _stichprobe(seed):
    """Zwei Merkmale je Lieferung: Box-Muller auf SplitMix64-Zahlen, mit numpy gerechnet (Band-Vergleich, keine Bitgleichheit nötig)."""
    rng = SplitMix64(seed)
    u = np.array([rng.random() for _ in range(3 * N)]).reshape(N, 3)
    r = np.sqrt(-2.0 * np.log(np.maximum(u[:, 0], 1e-12)))
    z = np.stack([r * np.cos(2 * math.pi * u[:, 1]), r * np.sin(2 * math.pi * u[:, 1])], axis=1)
    fehlerhaft = u[:, 2] < C.ANTEIL_FEHLERHAFT
    return z + fehlerhaft[:, None] * np.array(C.MU), fehlerhaft


def test_schaden_auf_einer_stichprobe():
    x, fehlerhaft = _stichprobe(2026)
    rng = SplitMix64(99)
    gruppe_a = np.array([rng.random() < 0.5 for _ in range(N)])
    a = ev.analyse(C.STANDARD_GEWICHT, 1.0)
    d = np.where(gruppe_a, 2.0, 0.0)                    # h = 1: A bis 2, B gar nicht; Reklamationen niemand
    w_alt, t0, _ = M.regel_ohne_antwort(C.MU)
    tn, _ = M.beste_schwelle(w_alt, C.MU, ev.spielraeume(1.0))
    g, tb, _ = M.bestes_gewicht(C.MU, ev.spielraeume(1.0))
    for w, t, soll in ((w_alt, t0, a.schaden_naiv), (w_alt, tn[0], a.schaden_alt), (M.richtung(g), tb, a.schaden_best)):
        z = x @ w
        noetig = (z - t) / w[0]                         # so weit müssten die Unterlagen gesenkt werden
        geaendert = (z >= t) & (noetig <= d)
        geprueft = (z >= t) & ~geaendert
        je = np.where(fehlerhaft, C.PREIS_VERPASST * ~geprueft, C.PREIS_UNNOETIG * geprueft)
        assert abs(je.mean() - soll) <= 4 * je.std() / math.sqrt(N)


def test_alte_gewichte_neue_schwelle_ist_ein_merkmal_mit_zwei_spielraeumen():
    """|mu| = 2; im Punktwert haben die Gruppen den Spielraum 0,8(1 + h) und 0,8(1 - h) (0,8 = altes Gewicht der Unterlagen bei Länge 1)."""
    gitter = np.arange(-6.0, 6.0, 1e-4)
    for h in C.UNTERSCHIEDE:
        sa, sb = 0.8 * (1 + h), 0.8 * (1 - h)
        v = (0.2 * 3 * 0.5 * (ndtr(gitter + sa - 2) + ndtr(gitter + sb - 2))
             + 0.8 * 0.5 * (ndtr(-(gitter + sa)) + ndtr(-(gitter + sb))))
        assert ev.analyse(C.STANDARD_GEWICHT, h).schaden_alt == pytest.approx(v.min(), abs=1e-8)


def test_voller_kreis_ist_nicht_besser():
    for h in C.UNTERSCHIEDE:
        winkel = np.radians(np.arange(0.0, 360.0, 1.0))
        w = np.stack([np.cos(winkel), np.sin(winkel)], axis=1)
        _, v = M.beste_schwelle(w, C.MU, ev.spielraeume(h))
        assert ev.analyse(C.STANDARD_GEWICHT, h).schaden_best <= v.min() + 1e-9
