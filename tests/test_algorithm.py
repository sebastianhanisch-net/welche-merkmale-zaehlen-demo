"""Kern gegen die Handrechnung mit vier Lieferungen und Eigenschaften der Formeln."""

import numpy as np
import pytest

import wmz_constants as C
import wmz_evaluation as ev
import wmz_model as M


def bilanz(mini, w, t, mit_antwort=True):
    """(Schaden als Summe: 3 je durchgelassene fehlerhafte, 1 je geprüfte einwandfreie; ändernde Personen; geprüfte Personen)."""
    x, fehlerhaft, d = mini
    d = d if mit_antwort else [[0.0, 0.0]] * 4
    aendert, geprueft = M.antwort(x, w, t, d)
    schaden = sum(3 for f, g in zip(fehlerhaft, geprueft) if f and not g) + sum(1 for f, g in zip(fehlerhaft, geprueft) if not f and g)
    return schaden, list(np.flatnonzero(aendert)), list(np.flatnonzero(geprueft))


SCHWELLEN = [k / 4 + 0.125 for k in range(-4, 160)]     # nie genau auf einem Punktwert


def bester(mini, w):
    return min(bilanz(mini, w, t)[0] for t in SCHWELLEN)


def test_gleiche_gewichte_ohne_antwort_fehlerfrei(mini):
    """Punktwerte 5, 5, 6, 7; Schwelle 5,5: nur die beiden fehlerhaften werden geprüft."""
    schaden, _, geprueft = bilanz(mini, (1, 1), 5.5, mit_antwort=False)
    assert schaden == 0 and geprueft == [2, 3]


def test_dieselbe_regel_mit_antwort(mini):
    """F_A liegt 0,5 darüber, senkt die Unterlagen (0,25) und geht durch: Schaden 3."""
    schaden, aendert, geprueft = bilanz(mini, (1, 1), 5.5)
    assert schaden == 3 and aendert == [2] and geprueft == [3]


def test_nur_die_schwelle_neu_setzen(mini):
    """Bei t = 3,5 wird nur E_B unnötig geprüft (Schaden 1); keine Schwelle ist bei Gewichten 1 : 1 fehlerfrei."""
    schaden, _, geprueft = bilanz(mini, (1, 1), 3.5)
    assert schaden == 1 and geprueft == [0, 2, 3]
    assert bester(mini, (1, 1)) == 1


def test_anderes_gewicht_wird_fehlerfrei(mini):
    """Gewichte 1 : 3, Schwelle 7,5: E_A ändert (0,75), F_A kann die 2,5 nicht aufholen."""
    schaden, aendert, geprueft = bilanz(mini, (1, 3), 7.5)
    assert schaden == 0 and aendert == [1] and geprueft == [2, 3]
    x = np.array(mini[0])
    assert x[1] @ np.array([1.0, 3.0]) - 7.5 == pytest.approx(1.5) and 1.5 * 0.5 == 0.75


def test_nur_die_reklamationen(mini):
    """w = (0, 1): einwandfrei 1 und 2, fehlerhaft 2 und 1; bei jeder Schwelle zwei Fehler, mindestens Schaden 2."""
    assert bester(mini, (0, 1)) == 2
    fehler = []
    for t in SCHWELLEN:
        _, fehlerhaft, _ = mini
        _, _, geprueft = bilanz(mini, (0, 1), t)
        fehler.append(sum((i in geprueft) != f for i, f in enumerate(fehlerhaft)))
    assert min(fehler) == 2


def test_fehlerfrei_nur_bei_viel_gewicht_auf_den_reklamationen(mini):
    verhaeltnisse = [q / 4 for q in range(0, 33) if bester(mini, (1.0, q / 4)) == 0]
    assert verhaeltnisse == [2.25 + 0.25 * i for i in range(11)]          # 2,25 bis 4,75


def test_gleichstand_wird_geaendert():
    aendert, geprueft = M.antwort([[3.0, 0.0], [3.0 + 1e-9, 0.0]], (1, 0), 1.0, [[2.0, 0.0], [2.0, 0.0]])
    assert list(aendert) == [True, False] and list(geprueft) == [False, True]


def test_billigstes_merkmal():
    """Die Reichweite auf dem Punktwert ist das größte Gewicht mal Spielraum über die Merkmale."""
    assert M.reichweiten(np.array([0.6, 0.8]), [[2.0, 0.0], [0.0, 1.0], [1.0, 1.0]]) == pytest.approx([1.2, 0.8, 0.8])


def test_ordnung_der_vergleichswerte():
    for h in C.UNTERSCHIEDE:
        a = ev.analyse(C.STANDARD_GEWICHT, h)
        assert a.schaden_best <= a.schaden_alt + 1e-12 <= a.schaden_naiv + 1e-12
        assert a.schaden_best <= a.schaden_dein + 1e-12
        assert a.schaden_alt < a.schaden_streichen


def test_ohne_unterschied_genuegt_die_neue_schwelle():
    a = ev.analyse(C.STANDARD_GEWICHT, 0.0)
    assert a.schaden_alt == pytest.approx(a.schaden_ohne, abs=1e-9) and a.schaden_best == pytest.approx(a.schaden_ohne, abs=1e-9)
    assert a.gewicht_best == pytest.approx(4 / 7, abs=1e-4)


def test_spiegelbildlich_ebenso():
    s = ev.spiegelbild()
    assert s["neu"] == pytest.approx(s["ohne"], abs=1e-7) and s["best"] == pytest.approx(s["ohne"], abs=1e-6)


def test_streichen_haengt_nicht_an_h_und_ist_an_jeder_stufe_schlechter():
    werte = [ev.analyse(C.STANDARD_GEWICHT, h) for h in C.UNTERSCHIEDE]
    assert max(a.schaden_streichen for a in werte) - min(a.schaden_streichen for a in werte) < 1e-9
    assert all(a.schaden_streichen > a.schaden_alt for a in werte)


def test_gewinn_des_gewichts_waechst_mit_h():
    gewinne = [ev.gewinn_gewicht(ev.analyse(C.STANDARD_GEWICHT, h)) for h in C.UNTERSCHIEDE]
    assert all(b >= a - 1e-9 for a, b in zip(gewinne, gewinne[1:])) and gewinne[-1] > gewinne[0] + 0.02


def test_reglerwert_57_ist_das_alte_gewicht():
    a = ev.analyse(C.GEWICHT_ALT_REGLER, 0.75)
    assert a.gewicht == C.GEWICHT_ALT and a.schaden_dein == a.schaden_alt
    # 58 % ist nicht mehr das alte Gewicht
    assert ev.analyse(58, 0.75).schaden_dein != a.schaden_alt


def test_kurve_enthaelt_die_marken():
    for h in (0.0, 0.75, 1.0):
        k = ev.kurve(h)
        a = ev.analyse(C.STANDARD_GEWICHT, h)
        assert k["schaden"][0] == pytest.approx(a.schaden_streichen, abs=1e-9)
        assert k["schaden"].min() == pytest.approx(a.schaden_best, abs=1e-4) and k["schaden"].min() >= a.schaden_best - 1e-12
