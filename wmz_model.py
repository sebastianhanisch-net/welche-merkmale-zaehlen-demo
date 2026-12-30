"""Rechenkern: zwei Merkmale, eine lineare Regel, Lieferanten mit Gruppen verschiedenen Spielraums. Alles exakt aus den Normalverteilungen, ohne Stichprobe.

Die Regel hat Gewichte w (Länge 1) und eine Schwelle t; geprüft wird, wenn w·x >= t. Eine Gruppe kann Merkmal i um höchstens spielraum[i] senken und ändert das
Merkmal, mit dem sie den Punktwert am weitesten senkt: Reichweite r = max_i |w_i| · spielraum[i]. Wer t <= w·x <= t + r liegt, kommt unter die Schwelle und wird
nicht geprüft; geprüft wird also nach der Antwort, wenn w·x - r >= t. Weil w die Länge 1 hat, ist der Punktwert normalverteilt mit Streuung 1 um w·mu."""

import math

import numpy as np
from scipy.special import ndtr

import wmz_constants as C


def richtung(anteil_unterlagen):
    """Gewichtsvektor der Länge 1 zum Anteil der Unterlagen w1 / (w1 + w2); Eingabe Zahl oder Feld, Ausgabe [..., 2]."""
    g = np.asarray(anteil_unterlagen, dtype=float)
    w = np.stack([g, 1.0 - g], axis=-1)
    return w / np.linalg.norm(w, axis=-1, keepdims=True)


def reichweiten(w, spielraeume):
    """Je Gruppe die Senkung des Punktwerts, die sie erreicht. w [..., 2], spielraeume [Gruppen, 2] -> [..., Gruppen]."""
    return np.max(np.abs(np.asarray(w, dtype=float))[..., None, :] * np.asarray(spielraeume, dtype=float), axis=-1)


def teile(t, w, mu, spielraeume, anteile=C.ANTEIL_GRUPPEN):
    """(Anteil unnötig geprüfter einwandfreier, Anteil durchgelassener fehlerhafter Lieferungen) bei Schwelle t. t und w werden gegeneinander ausgedehnt."""
    t = np.asarray(t, dtype=float)
    a = np.asarray(w, dtype=float) @ np.asarray(mu, dtype=float)
    r = reichweiten(w, spielraeume)
    fp = sum(p * ndtr(-(t + r[..., g])) for g, p in enumerate(anteile))
    fn = sum(p * ndtr(t + r[..., g] - a) for g, p in enumerate(anteile))
    return fp, fn


def schaden(t, w, mu, spielraeume, anteile=C.ANTEIL_GRUPPEN, anteil_fehlerhaft=C.ANTEIL_FEHLERHAFT,
            preis_verpasst=C.PREIS_VERPASST, preis_unnoetig=C.PREIS_UNNOETIG):
    fp, fn = teile(t, w, mu, spielraeume, anteile)
    return anteil_fehlerhaft * preis_verpasst * fn + (1.0 - anteil_fehlerhaft) * preis_unnoetig * fp


def beste_schwelle(w, mu, spielraeume, anteile=C.ANTEIL_GRUPPEN, **preise):
    """Beste Schwelle je Gewichtsvektor: Raster über [-9, 9], dann zweimal verfeinert; bei Gleichstand die kleinste Schwelle. w [n, 2] -> (t [n], Schaden [n])."""
    w = np.atleast_2d(np.asarray(w, dtype=float))
    grob = np.arange(-9.0, 9.0 + 1e-9, 0.02)
    v = schaden(grob[None, :], w[:, None, :], mu, spielraeume, anteile, **preise)
    mitte = grob[np.argmin(v, axis=1)]
    breite = 0.02
    zeilen = np.arange(len(w))
    for _ in range(2):
        feld = mitte[:, None] + np.linspace(-breite, breite, 201)[None, :]
        vf = schaden(feld, w[:, None, :], mu, spielraeume, anteile, **preise)
        j = np.argmin(vf, axis=1)
        mitte, wert = feld[zeilen, j], vf[zeilen, j]
        breite /= 100.0
    return mitte, wert


def bestes_gewicht(mu, spielraeume, anteile=C.ANTEIL_GRUPPEN, **preise):
    """Bester Anteil der Unterlagen im Punktwert samt Schwelle und Schaden. Suche in ganzen Prozent und beim alten Gewicht, dann in Schritten von 0,01 Prozent.

    Bei gleichem Schaden gewinnt der größere Anteil der Unterlagen (die Kandidaten stehen absteigend)."""
    alt = float(mu[0]) / float(mu[0] + mu[1])
    grob = np.sort(np.append(np.arange(0, 101) / 100.0, alt))[::-1]
    _, v = beste_schwelle(richtung(grob), mu, spielraeume, anteile, **preise)
    mitte = grob[int(np.argmin(v))]
    fein = np.clip(mitte + np.arange(100, -101, -1) / 10000.0, 0.0, 1.0)       # enthält die Mitte selbst
    kandidaten = np.sort(np.append(fein, mitte))[::-1]
    t, vf = beste_schwelle(richtung(kandidaten), mu, spielraeume, anteile, **preise)
    j = int(np.argmin(vf))
    return float(kandidaten[j]), float(t[j]), float(vf[j])


def regel_ohne_antwort(mu, anteil_fehlerhaft=C.ANTEIL_FEHLERHAFT, preis_verpasst=C.PREIS_VERPASST, preis_unnoetig=C.PREIS_UNNOETIG):
    """Alte Regel: Gewichte proportional zu mu, Schwelle mit dem kleinsten Schaden, wenn niemand etwas ändert. Rückgabe (w, t0, Schaden ohne Anpassung)."""
    m = float(np.linalg.norm(mu))
    w = np.asarray(mu, dtype=float) / m
    t0 = m / 2.0 + math.log((1.0 - anteil_fehlerhaft) * preis_unnoetig / (anteil_fehlerhaft * preis_verpasst)) / m
    ohne = anteil_fehlerhaft * preis_verpasst * ndtr(t0 - m) + (1.0 - anteil_fehlerhaft) * preis_unnoetig * ndtr(-t0)
    return w, t0, float(ohne)


def antwort(x, w, t, spielraeume_je_person):
    """Regel für einzelne Lieferungen: (ändert, wird geprüft). spielraeume_je_person [n, 2]; w beliebig skaliert, nicht negativ.

    Geändert wird, wenn der Punktwert die Schwelle erreicht und die Senkung genügt (Gleichstand: es wird geändert)."""
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    z = x @ w
    r = np.max(np.abs(w)[None, :] * np.asarray(spielraeume_je_person, dtype=float), axis=1)
    erreicht = z >= t
    aendert = erreicht & (z - t <= r) & (r > 0)
    return aendert, erreicht & ~aendert
