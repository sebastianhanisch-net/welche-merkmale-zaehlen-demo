"""Verdikt an von Hand gesetzten Werten: beide Zweige, die Grenze und jede Zahl im Text (DEMO-PLAYBOOK §12)."""

import dataclasses

import wmz_evaluation as ev

BASIS = ev.Analysis(
    gewicht_regler=57, gewicht=4 / 7, unterschied=0.5, spielraum_a=1.5, spielraum_b=0.5, schaden_ohne=0.2, schaden_naiv=0.4, schaden_alt=0.3,
    schaden_dein=0.3, schaden_streichen=0.5, schaden_best=0.25, gewicht_best=0.4, unnoetig_a_best=5.0, unnoetig_b_best=25.0,
)


def mit(**neu):
    return dataclasses.replace(BASIS, **neu)


def test_gewinn_nennt_zahlen_und_verhaeltnis():
    art, text = ev.verdict_gewicht(mit())
    assert art == "success"
    assert "Schaden 0,500 statt 0,300 (alte Gewichte, beste Schwelle)" in text
    assert "**Ein anderes Gewicht spart darüber hinaus 0,050** (0,300 → 0,250)" in text
    assert "die neue Schwelle spart gegenüber der alten 0,100, also das 2,0-Fache" in text


def test_kein_gewinn_unter_der_grenze():
    art, text = ev.verdict_gewicht(mit(schaden_best=0.2995))
    assert art == "info" and "praktisch nichts" in text and "weniger als 0,001" in text and "Fache" not in text
    assert "Die Unterlagen zu streichen ist hier schlechter" in text


def test_grenze_ist_nicht_streng_unterschritten():
    assert ev.verdict_gewicht(mit(schaden_alt=0.301, schaden_best=0.299))[0] == "success"      # 0,002
    assert ev.verdict_gewicht(mit(schaden_alt=0.3, schaden_best=0.2991))[0] == "info"          # 0,0009


def test_komma_und_kurze_zahlen():
    assert ev.komma(-0.0000001) == "0,000" and ev.komma(-0.5, 2) == "−0,50"
    assert [ev.zahl_kurz(v) for v in (0.0, 0.25, 1.0, 1.75, 2.0)] == ["0", "0,25", "1", "1,75", "2"]
    assert ev.prozent(0.4456) == "45 %" and ev.anteil_aus_regler(57) == 4 / 7 and ev.anteil_aus_regler(30) == 0.3
