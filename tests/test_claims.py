"""Jede Zahl aus README, App-Texten, Hilfetexten und Preset-Texten, neu gerechnet.

Die Rechnung hier ist bewusst eigenständig (eigene Formeln mit math.erfc bzw. scipy.special.ndtr, eigene Suche über Rastern), damit sie nicht nur den Code der Demo
wiederholt. Verglichen wird die gerundete Anzeige."""

import math
import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from scipy.special import ndtr
from streamlit.testing.v1 import AppTest

import wmz_constants as C

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")

MU = (1.6, 1.2)
ALT = 4 / 7


def komma(x, stellen=3):
    return f"{x:.{stellen}f}".replace(".", ",")


def _einheit(g):
    n = math.hypot(g, 1 - g)
    return g / n, (1 - g) / n


def _teile(t, g, mu, gruppen, anteile):
    """(unnötig geprüfte Einwandfreie, durchgelassene Fehlerhafte); t als Feld."""
    w1, w2 = _einheit(g)
    a = w1 * mu[0] + w2 * mu[1]
    fp = sum(p * ndtr(-(t + max(w1 * d1, w2 * d2))) for p, (d1, d2) in zip(anteile, gruppen))
    fn = sum(p * ndtr(t + max(w1 * d1, w2 * d2) - a) for p, (d1, d2) in zip(anteile, gruppen))
    return fp, fn


def _schaden(t, g, mu, gruppen, anteile):
    fp, fn = _teile(t, g, mu, gruppen, anteile)
    return 0.6 * fn + 0.8 * fp


_GROB = np.arange(-8.0, 8.0, 0.02)


def beste(g, mu, gruppen, anteile=(0.5, 0.5)):
    """(Schaden, Schwelle) bei Gewicht g: grobes Raster, dann fein um das Minimum."""
    v = _schaden(_GROB, g, mu, gruppen, anteile)
    t = _GROB[int(np.argmin(v))]
    for breite in (0.02, 0.0004):
        fein = np.linspace(t - breite, t + breite, 101)
        vf = _schaden(fein, g, mu, gruppen, anteile)
        t = fein[int(np.argmin(vf))]
    return float(vf.min()), float(t)


@lru_cache(maxsize=None)
def bestes_gewicht(mu, gruppen, anteile=(0.5, 0.5)):
    kandidaten = [i / 100 for i in range(101)] + [mu[0] / (mu[0] + mu[1])]
    werte = [beste(g, mu, gruppen, anteile)[0] for g in kandidaten]
    g0 = kandidaten[int(np.argmin(werte))]
    fein = [min(1.0, max(0.0, g0 + k / 2000)) for k in range(-20, 21)]
    werte = [beste(g, mu, gruppen, anteile)[0] for g in fein]
    return min(werte), fein[int(np.argmin(werte))]


def gruppen(h):
    return ((1 + h, 0.0), (1 - h, 0.0))


def alte_regel(mu, gr, anteile=(0.5, 0.5)):
    m = math.hypot(*mu)
    g = mu[0] / (mu[0] + mu[1])
    t0 = m / 2 + math.log(0.8 / 0.6) / m
    return float(_schaden(np.array(t0), g, mu, gr, anteile)), t0


def ohne_anpassung(mu):
    m = math.hypot(*mu)
    t0 = m / 2 + math.log(0.8 / 0.6) / m
    return 0.6 * ndtr(t0 - m) + 0.8 * ndtr(-t0)


def werte_fuer(h, gewicht=57):
    g = ALT if gewicht == 57 else gewicht / 100
    gr = gruppen(h)
    best, g_best = bestes_gewicht(MU, gr)
    return {"naiv": alte_regel(MU, gr)[0], "neu": beste(ALT, MU, gr)[0], "dein": beste(g, MU, gr)[0], "streich": beste(0.0, MU, gr)[0],
            "best": best, "g_best": g_best, "ohne": ohne_anpassung(MU)}


def tabelle(kopfzeile_beginnt):
    zeilen = README.splitlines()
    start = next(i for i, z in enumerate(zeilen) if z.startswith(kopfzeile_beginnt))
    daten = []
    for z in zeilen[start + 2:]:
        if not z.startswith("|"):
            break
        daten.append([zelle.strip() for zelle in z.strip("|").split("|")])
    return daten


def test_tabelle_nach_unterschied_der_gruppen():
    daten = tabelle("| h | Spielraum A / B")
    assert [z[0] for z in daten] == ["0", "0,25", "0,5", "0,75", "1"]
    for h_text, spiel, naiv, neu, best, gewicht, streich, holt_s, holt_g in daten:
        h = float(h_text.replace(",", "."))
        w = werte_fuer(h)
        assert spiel == f"{komma(1 + h, 2).rstrip('0').rstrip(',')} / {komma(1 - h, 2).rstrip('0').rstrip(',')}"
        assert (naiv, neu, best, streich) == (komma(w["naiv"]), komma(w["neu"]), komma(w["best"]), komma(w["streich"])), h
        assert gewicht == f"{100 * w['g_best']:.0f} %"
        mehr = w["naiv"] - w["ohne"]
        assert holt_s == f"{100 * (w['naiv'] - w['neu']) / mehr:.0f} %" and holt_g == f"{abs(100 * (w['neu'] - w['best']) / mehr):.0f} %", h


def test_kernsatz_haelfte_und_zehntel():
    w = werte_fuer(0.75)
    mehr = w["naiv"] - w["ohne"]
    assert 0.45 < (w["naiv"] - w["neu"]) / mehr < 0.55 and 0.08 < (w["neu"] - w["best"]) / mehr < 0.12
    assert "etwa die Hälfte des Mehrschadens zurück, das neue Gewicht noch ein Zehntel" in README


def test_tabelle_je_100_in_der_voreinstellung():
    gr = gruppen(0.75)
    m = math.hypot(*MU)
    t0 = m / 2 + math.log(0.8 / 0.6) / m
    _, tn = beste(ALT, MU, gr)
    best, g_best = bestes_gewicht(MU, gr)
    _, tb = beste(g_best, MU, gr)
    saetze = [_teile(np.array(t), g, MU, gr, (0.5, 0.5)) for g, t in ((ALT, t0), (ALT, tn), (g_best, tb))]
    daten = tabelle("| | alte Regel | neue Schwelle")
    assert [z[0] for z in daten] == ["unnötig geprüfte Einwandfreie", "durchgelassene Fehlerhafte"]
    assert daten[0][1:] == [f"{100 * s[0]:.0f}" for s in saetze]
    assert daten[1][1:] == [f"{100 * s[1]:.0f}" for s in saetze]
    # „rund 1 durchgelassene je 100 Fehlerhafte, weniger als 1 unnötige Prüfung je 100 Einwandfreie“
    assert 0.5 < 100 * (saetze[1][1] - saetze[2][1]) < 1.5 and 0 < 100 * (saetze[1][0] - saetze[2][0]) < 1


def test_flacher_bereich_um_das_beste_gewicht():
    gr = gruppen(0.75)
    best, _ = bestes_gewicht(MU, gr)
    nahe = [g / 1000 for g in range(0, 1001) if beste(g / 1000, MU, gr)[0] <= best + 0.001]
    assert f"{100 * min(nahe):.0f}" == "41" and f"{100 * max(nahe):.0f}" == "48"
    assert "zwischen etwa 41 % und 48 % liegt höchstens 0,001 über dem Besten" in README


def test_gruppe_b_wird_oefter_unnoetig_geprueft():
    gr = gruppen(0.75)
    best, g_best = bestes_gewicht(MU, gr)
    _, tb = beste(g_best, MU, gr)
    ua, ub = (100 * _teile(np.array(tb), g_best, MU, [gr[i]], (1.0,))[0] for i in range(2))
    assert f"{ub:.0f}" == "25" and f"{ua:.0f}" == "5"
    assert "25 gegen 5 von 100 einwandfreien" in README
    assert gr[1] == (0.25, 0.0)              # „wenig ändern“, nicht „nichts“


def test_spiegelbildliches_beispiel():
    mu = (math.sqrt(2), math.sqrt(2))
    gr = ((2.0, 0.0), (0.0, 2.0))
    ohne = ohne_anpassung(mu)
    naiv = alte_regel(mu, gr)[0]
    neu = beste(0.5, mu, gr)[0]
    best, _ = bestes_gewicht(mu, gr)
    assert best == pytest.approx(ohne, abs=1e-5) and neu == pytest.approx(ohne, abs=1e-5)
    satz = f"ohne Anpassung {komma(ohne)}, mit der alten Regel {komma(naiv)} und mit neuer Schwelle {komma(neu)}"
    assert satz in README.replace("ist der Schaden ", "")
    assert "je 1,41" in README and komma(mu[0], 2) == "1,41"


def test_vertauschte_aussagekraft():
    mu = (1.2, 1.6)
    gr = gruppen(1.0)
    g = 3 / 7
    m = math.hypot(*mu)
    t0 = m / 2 + math.log(0.8 / 0.6) / m
    naiv = float(_schaden(np.array(t0), g, mu, gr, (0.5, 0.5)))
    neu, streich = beste(g, mu, gr)[0], beste(0.0, mu, gr)[0]
    assert streich < naiv and neu < streich
    assert f"beim Streichen {komma(streich)}, mit der alten Regel {komma(naiv)} und mit neuer Schwelle {komma(neu)}" in README


def raster():
    streich, als_naiv, gewinne = 0, 0, []
    for phi in (20, 30, 37, 45, 53, 60, 70):
        mu = (2 * math.cos(math.radians(phi)), 2 * math.sin(math.radians(phi)))
        for h in (0.25, 0.5, 0.75, 1.0):
            for p in (0.25, 0.5, 0.75):
                gr, anteile = gruppen(h), (p, 1 - p)
                g = mu[0] / (mu[0] + mu[1])
                naiv = alte_regel(mu, gr, anteile)[0]
                neu = beste(g, mu, gr, anteile)[0]
                nur2 = beste(0.0, mu, gr, anteile)[0]
                best, _ = bestes_gewicht(mu, gr, anteile)
                streich += nur2 > neu + 1e-9
                als_naiv += nur2 > naiv + 1e-9
                gewinne.append(neu - best)
    return {"faelle": len(gewinne), "streichen_schlechter": streich, "streichen_schlechter_als_naiv": als_naiv,
            "gewinn_median": float(np.median(gewinne)), "gewinn_q90": float(np.quantile(gewinne, 0.9)), "gewinn_max": max(gewinne),
            "gewinn_ueber_001": sum(x > 0.01 for x in gewinne)}


def test_raster_der_84_faelle():
    r = raster()
    erwartet = C.RASTER
    for schluessel in ("faelle", "streichen_schlechter", "streichen_schlechter_als_naiv", "gewinn_ueber_001"):
        assert r[schluessel] == erwartet[schluessel], schluessel
    for schluessel in ("gewinn_median", "gewinn_q90", "gewinn_max"):
        assert komma(r[schluessel]) == komma(erwartet[schluessel]), schluessel
    assert komma(r["gewinn_median"]) == "0,002" and "0,002 / 0,013 / 0,027" in README
    for text in (f"| {r['streichen_schlechter']} von 84 |", f"| {r['streichen_schlechter_als_naiv']} von 84 |", f"| {r['gewinn_ueber_001']} von 84 |"):
        assert text in README
    for mu_text in ("1,88", "0,68"):
        assert mu_text in README
    assert komma(2 * math.cos(math.radians(20)), 2) == "1,88" and komma(2 * math.sin(math.radians(20)), 2) == "0,68"


def test_saetze_der_readme():
    m = 2.0
    t0 = m / 2 + math.log(0.8 / 0.6) / m
    for satz in [
        "einwandfrei normalverteilt um 0, fehlerhaft um 1,6",
        "einwandfrei um 0, fehlerhaft um 1,2",
        "Der Abstand der Klassen in beiden Merkmalen zusammen ist 2.",
        f"Unterlagen 4/7, in der App „57 %“) und die **alte Schwelle** ({komma(t0, 2)}",
        f"Schaden {komma(ohne_anpassung(MU))}.",
        "eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1",
        "Anteil fehlerhaft 0,2",
    ]:
        assert satz in README, satz
    assert math.hypot(*MU) == pytest.approx(2.0)


def test_handbeispiel_der_readme():
    """Die vier Lieferungen der README mit eigener Antwortregel (billigste Senkung der Unterlagen, höchstens 2)."""
    liste = [((4, 1), False, 0), ((3, 2), False, 2), ((4, 2), True, 2), ((6, 1), True, 0)]

    def schaden(w, t, antwort=True):
        summe = 0
        for (m1, m2), fehlerhaft, d in liste:
            z = w[0] * m1 + w[1] * m2
            geprueft = z >= t and not (antwort and w[0] > 0 and (z - t) / w[0] <= d and d > 0)
            summe += 3 if (fehlerhaft and not geprueft) else (1 if (geprueft and not fehlerhaft) else 0)
        return summe

    schwellen = [k / 4 + 0.125 for k in range(0, 200)]
    assert schaden((1, 1), 5.5, antwort=False) == 0 and schaden((1, 1), 5.5) == 3
    assert min(schaden((1, 1), t) for t in schwellen) == 1 and schaden((1, 1), 3.5) == 1
    assert schaden((1, 3), 7.5) == 0
    assert min(schaden((0, 1), t) for t in schwellen) == 2


def _app(**params):
    at = AppTest.from_file(str(ROOT / "app.py"))
    for k, v in params.items():
        at.query_params[k] = v
    at.run(timeout=int(os.environ.get("APPTEST_TIMEOUT", "300")))
    assert not at.exception
    return at


def _texte(at) -> str:
    return "\n".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for art in (at.success, at.info, at.warning) for e in art])


def test_zahlen_im_festen_app_text():
    at = _app()
    text = _texte(at)
    s = (math.sqrt(2), math.sqrt(2))
    gr = ((2.0, 0.0), (0.0, 2.0))
    for satz in [
        "fehlerhafte im Mittel bei 1,6 (Unterlagen) und 1,2 (Reklamationen)",
        "(57 % Unterlagen)",
        "Eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1. Von 100 Lieferungen sind im Mittel 20 fehlerhaft",
        "um bis zu 2 senken",
        f"Ohne Anpassung ist der Schaden {komma(ohne_anpassung(s))}, mit der alten Regel {komma(alte_regel(s, gr)[0])}, mit neuer Schwelle {komma(beste(0.5, s, gr)[0])}",
        "in **84 von 84** Fällen",
        "schlechter als die alte Regel in 63 von 84 Fällen",
        "im Median 0,002, höchstens 0,027; mehr als 0,01 in 14 von 84",
        "von Unterlagen 1,88 und Reklamationen 0,68 bis umgekehrt",
        "25 gegen 5 von 100 einwandfreien",
        r"\approx 1{,}14",
        r"$\mu = (1{,}6;\ 1{,}2)$", r"$\pi = 0{,}2$", r"$c_F = 3$, $c_E = 1$", "4/7",
    ]:
        assert satz in text.replace("\n", " "), satz


def test_zahlen_in_hilfetexten_und_presets():
    at = _app()
    regler = {s.label: s.proto.help for s in at.sidebar.slider}
    assert "57 % ist das alte Gewicht" in regler["Gewicht der Unterlagen"] and "0 % streicht" in regler["Gewicht der Unterlagen"]
    h = C.PRESET_HELP
    w0, w75, w1 = werte_fuer(0.0), werte_fuer(0.75), werte_fuer(1.0)
    assert f"Schaden {komma(w0['neu'])} wie ohne Anpassung" in h["Alle gleich"] and komma(w0["neu"]) == komma(w0["ohne"])
    assert "um bis zu 1 senken" in h["Alle gleich"]
    assert (f"neue Schwelle {komma(w75['neu'])}, bestes Gewicht {komma(w75['best'])}, Unterlagen streichen {komma(w75['streich'])}" in h["Verschiedene Lieferanten"])
    assert "A bis 1,75, B bis 0,25" in h["Verschiedene Lieferanten"]
    assert (f"neue Schwelle {komma(w1['neu'])}, bestes Gewicht {komma(w1['best'])}, Unterlagen streichen {komma(w1['streich'])}" in h["B kann nichts ändern"])
    assert "A bis 2, B gar nicht" in h["B kann nichts ändern"]
    assert C.PRESETS["Alle gleich"]["unterschied"] == 0 and C.PRESETS["Verschiedene Lieferanten"]["unterschied"] == 0.75


@pytest.mark.parametrize("gewicht,h", [(57, 0.75), (0, 0.0), (100, 1.0), (30, 0.5), (57, 0.25)])
def test_kennzahlen_und_verdikt_der_app(gewicht, h):
    at = _app(gewicht=str(gewicht), unterschied=str(h))
    w = werte_fuer(h, gewicht)
    werte = {m.label: m.value for m in at.metric}
    assert werte == {"Unterlagen streichen": komma(w["streich"]), "Alte Gewichte": komma(w["neu"]), "Ihr Gewicht": komma(w["dein"]),
                     "Bestes Gewicht": komma(w["best"])}
    text = _texte(at)
    assert f"Schaden {komma(w['streich'])} statt {komma(w['neu'])}" in text
    assert f"Bestes Gewicht: **{100 * w['g_best']:.0f} % Unterlagen**" in text
    assert f"Mit der alten Regel (alte Gewichte, alte Schwelle) ist der Schaden {komma(w['naiv'])}, ohne Anpassung {komma(w['ohne'])}" in text
    gewinn = w["neu"] - w["best"]
    if gewinn < 0.001:
        assert "praktisch nichts" in text
    else:
        schwelle = w["naiv"] - w["neu"]
        assert f"**Ein anderes Gewicht spart darüber hinaus {komma(gewinn)}** ({komma(w['neu'])} → {komma(w['best'])})" in text
        assert f"die neue Schwelle spart gegenüber der alten {komma(schwelle)}" in text
        assert f"also das {komma(schwelle / gewinn, 1)}-Fache" in text
    assert not re.search(r"\d\.\d{2,} (von|statt)", text), "Dezimalpunkt im sichtbaren Text"


def test_gewinn_wenn_eine_gruppe_nichts_aendern_kann():
    gr = gruppen(1.0)
    neu, best = beste(ALT, MU, gr)[0], bestes_gewicht(MU, gr)[0]
    satz = f"wenn eine Gruppe nichts ändern kann {komma(neu - best)}, fast so viel wie die neue Schwelle ({komma(alte_regel(MU, gr)[0] - neu)})"
    assert satz in " ".join(README.split()), satz
