"""Randfälle: Gewicht 0 und 100, h an den Enden, jedes Preset mit erwarteter Verdikt-Zeile, Eingaben aus der Adresszeile."""

import numpy as np
import pytest

import wmz_constants as C
import wmz_evaluation as ev
import wmz_model as M
import wmz_presets as P
import wmz_visualization as vis


@pytest.mark.parametrize("gewicht", [C.GEWICHT_MIN, C.GEWICHT_MAX])
@pytest.mark.parametrize("h", [C.UNTERSCHIEDE[0], C.UNTERSCHIEDE[-1]])
def test_ecken_der_regler(gewicht, h):
    a = ev.analyse(gewicht, h)
    for wert in (a.schaden_ohne, a.schaden_naiv, a.schaden_alt, a.schaden_dein, a.schaden_streichen, a.schaden_best):
        assert C.Y_SCHADEN[0] <= wert <= C.Y_SCHADEN[1]
    assert 0 <= a.gewicht_best <= 1 and 0 <= a.unnoetig_a_best <= 100 and 0 <= a.unnoetig_b_best <= 100


def test_gewicht_null_ist_streichen_und_gruppe_b_ohne_spielraum():
    a = ev.analyse(0, 1.0)
    assert a.schaden_dein == pytest.approx(a.schaden_streichen, abs=1e-12) and a.spielraum_b == 0.0
    assert M.reichweiten(M.richtung(0.0), ev.spielraeume(1.0)) == pytest.approx([0.0, 0.0])   # Reklamationen ändert niemand


def test_alle_kurven_liegen_im_bild():
    for h in C.UNTERSCHIEDE:
        k = ev.kurve(h)
        assert len(k["anteil"]) == 101 and C.Y_SCHADEN[0] < k["schaden"].min() and k["schaden"].max() < C.Y_SCHADEN[1]


@pytest.mark.parametrize("name,art,anfang", [
    ("Alle gleich", "info", "praktisch nichts"),
    ("Verschiedene Lieferanten", "success", "spart darüber hinaus 0,010"),
    ("B kann nichts ändern", "success", "spart darüber hinaus 0,027"),
])
def test_jedes_preset_hat_seine_verdikt_zeile(name, art, anfang):
    a = ev.analyse(C.PRESETS[name]["gewicht"], C.PRESETS[name]["unterschied"])
    got, text = ev.verdict_gewicht(a)
    assert got == art and anfang in text and "streichen ist hier schlechter" in text


def test_werte_aus_der_adresszeile_werden_begrenzt_und_eingerastet():
    g, h = P.SETTING_SPECS["gewicht_wahl"], P.SETTING_SPECS["unterschied_wahl"]
    assert P.einrasten(-5.0, g) == 0 and P.einrasten(999.0, g) == 100 and P.einrasten(33.6, g) == 34
    assert P.einrasten(-1.0, h) == 0.0 and P.einrasten(9.0, h) == 1.0 and P.einrasten(0.3, h) == 0.25 and P.einrasten(0.9, h) == 1.0


def test_bild_zeigt_marken_und_vergleichslinien():
    a = ev.analyse(30, 0.75)
    fig = vis.figur_kurve(ev.kurve(0.75), a)
    spuren = {t.name: t for t in fig.data}
    assert list(spuren["Unterlagen gestrichen"].x) == [0.0] and list(spuren["Ihr Gewicht"].x) == [30.0]
    assert spuren["altes Gewicht"].x[0] == pytest.approx(400 / 7)
    assert spuren["bestes Gewicht"].x[0] == pytest.approx(100 * a.gewicht_best)
    assert set(spuren["alte Regel"].y) == {a.schaden_naiv} and set(spuren["ohne Anpassung"].y) == {a.schaden_ohne}
    assert np.all(np.diff(fig.data[0].x) > 0)


def test_alle_achsen_sind_fest():
    fig = vis.figur_kurve(ev.kurve(0.75), ev.analyse(57, 0.75))
    achsen = [fig.layout[k] for k in fig.layout.to_plotly_json() if k.startswith(("xaxis", "yaxis"))]
    assert achsen and all(x.fixedrange for x in achsen)
