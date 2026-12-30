"""AppTest: Standard, jedes Preset, jeder Regler an den Rändern, Permalink, PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import wmz_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**params) -> AppTest:
    at = AppTest.from_file(APP_PATH)
    for key, value in params.items():
        at.query_params[key] = value
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _kennzahlen(at) -> dict:
    return {m.label: m.value for m in at.metric}


def test_standard_zeigt_die_voreinstellung():
    at = _fresh_app()
    assert _kennzahlen(at) == {"Unterlagen streichen": "0,376", "Alte Gewichte": "0,275", "Ihr Gewicht": "0,275", "Bestes Gewicht": "0,264"}
    deltas = {m.label: m.delta for m in at.metric}
    assert deltas["Unterlagen streichen"] == "+0,102 ggü. alt" and deltas["Bestes Gewicht"] == "-0,010 ggü. alt"
    assert all(len(d) <= 25 for d in deltas.values() if d) and all(len(k) <= 25 for k in deltas)
    assert len(at.success) == 1 and "spart darüber hinaus 0,010" in at.success[0].value
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"


@pytest.mark.parametrize("name,best,art", [("Alle gleich", "0,219", "info"), ("Verschiedene Lieferanten", "0,264", "success"),
                                           ("B kann nichts ändern", "0,285", "success")])
def test_jedes_preset(name, best, art):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception
    assert _kennzahlen(at)["Bestes Gewicht"] == best
    assert len(getattr(at, art)) == 1


@pytest.mark.parametrize("wert", [C.GEWICHT_MIN, C.GEWICHT_MAX])
def test_gewicht_an_den_raendern(wert):
    at = _fresh_app()
    at.sidebar.slider(key="gewicht_wahl").set_value(wert).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]


@pytest.mark.parametrize("wert", [C.UNTERSCHIEDE[0], C.UNTERSCHIEDE[-1]])
def test_unterschied_an_den_raendern(wert):
    at = _fresh_app()
    at.sidebar.select_slider(key="unterschied_wahl").set_value(wert).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]


def test_nur_reklamationen_heisst_dein_gleich_gestrichen():
    at = _fresh_app(gewicht="0")
    k = _kennzahlen(at)
    assert k["Ihr Gewicht"] == k["Unterlagen streichen"]


def test_permalink_wird_uebernommen_und_eingerastet():
    at = _fresh_app(gewicht="120", unterschied="0.6")
    assert at.sidebar.slider(key="gewicht_wahl").value == 100
    assert at.sidebar.select_slider(key="unterschied_wahl").value == 0.5


@pytest.mark.parametrize("kaputt", ["abc", "nan", "inf", "-7", "1e99"])
def test_kaputte_adresszeile_bricht_nichts(kaputt):
    at = _fresh_app(gewicht=kaputt, unterschied=kaputt)
    assert 0 <= at.sidebar.slider(key="gewicht_wahl").value <= 100
    assert at.sidebar.select_slider(key="unterschied_wahl").value in C.UNTERSCHIEDE


def test_adresszeile_spiegelt_die_einstellung():
    at = _fresh_app()
    at.sidebar.slider(key="gewicht_wahl").set_value(20).run(timeout=TIMEOUT)
    assert at.query_params["gewicht"] in ("20", ["20"]) and at.query_params["unterschied"] in ("0.75", ["0.75"])


def test_die_nachfragen_stehen_in_expandern():
    at = _fresh_app()
    labels = [e.label for e in at.expander]
    assert "Verschieden allein genügt nicht" in labels and "Wie typisch ist das?" in labels


def test_pdf_wird_auf_klick_erzeugt():
    at = _fresh_app()
    assert not at.get("download_button")
    at.button(key="pdf_knopf").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert at.get("download_button")
    assert at.session_state["pdf"][0].startswith(b"%PDF")
    at.sidebar.slider(key="gewicht_wahl").set_value(10).run(timeout=TIMEOUT)
    assert not at.get("download_button")          # ein alter Bericht wird nicht zur neuen Einstellung angeboten
