"""Welche Merkmale soll die Regel zählen? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Wareneingangsprüfung: Eine Lieferung wird geprüft, wenn ihr Punktwert aus Unterlagen und früheren Reklamationen die Schwelle erreicht. Die Lieferanten kennen die Regel
und ändern ihre Unterlagen. Soll die Regel die Unterlagen streichen, anders gewichten oder nur die Schwelle neu setzen? Alles exakt aus zwei Normalverteilungen gerechnet.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import wmz_constants as C
import wmz_evaluation as ev
import wmz_texts as T
from wmz_layout import dunkles_design, kopf_css
from wmz_pdf_export import bericht
from wmz_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from wmz_visualization import figur_kurve

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Welche Merkmale soll die Regel zählen? – Sebastian Hanisch", layout="wide")

komma = ev.komma


@st.cache_data(show_spinner=False)
def _analyse(gewicht, h):
    return ev.analyse(gewicht, h)


@st.cache_data(show_spinner=False)
def _kurve(h):
    return ev.kurve(h)


@st.cache_data(show_spinner=False)
def _spiegelbild():
    return ev.spiegelbild()


def delta_alt(wert, alt):
    """Abstand zur neuen Schwelle mit altem Gewicht; kurz gehalten, mit ASCII-Minus, damit Streamlit den Pfeil richtig setzt."""
    diff = wert - alt
    if abs(diff) < 0.0005:
        return None
    return f"{'+' if diff > 0 else '-'}{komma(abs(diff))} ggü. alt"


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in wmz_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧮 Welche Merkmale soll die Regel zählen?")
st.markdown(T.INTRO)

with st.expander("So funktioniert die Regel mit Antwort", expanded=True):
    st.markdown(T.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    gewicht = st.slider("Gewicht der Unterlagen", C.GEWICHT_MIN, C.GEWICHT_MAX, key="gewicht_wahl", format="%d %%",
                        help=f"Anteil der Unterlagen am Punktwert, der Rest sind die Reklamationen. {C.GEWICHT_ALT_REGLER} % ist das alte Gewicht; 0 % streicht die Unterlagen.")
    h = st.select_slider("Wie verschieden sind die Lieferanten? (h)", options=list(C.UNTERSCHIEDE), format_func=ev.zahl_kurz, key="unterschied_wahl",
                         help="h = 0: alle können die Unterlagen gleich weit senken. h = 1: Gruppe A doppelt so weit wie bei h = 0, Gruppe B gar nicht.")
    st.caption(f"Gruppe A kann die Unterlagen um bis zu **{ev.zahl_kurz(1 + h)}** senken, Gruppe B um bis zu **{ev.zahl_kurz(1 - h)}**.")

sync_query_params({"gewicht_wahl": int(gewicht), "unterschied_wahl": float(h)})

a = _analyse(int(gewicht), float(h))
art_verdikt, text_verdikt = ev.verdict_gewicht(a)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3, m4 = st.columns(4)
# Delta immer als „mein Wert minus Referenz“ (alte Gewichte mit neuer Schwelle); delta_color="inverse" macht weniger Schaden grün.
m1.metric("Unterlagen streichen", komma(a.schaden_streichen), delta=delta_alt(a.schaden_streichen, a.schaden_alt), delta_color="inverse",
          help="Nur die Reklamationen zählen; beste Schwelle.")
m2.metric("Alte Gewichte", komma(a.schaden_alt), help=f"{C.GEWICHT_ALT_REGLER} % Unterlagen; beste Schwelle.")
m3.metric("Ihr Gewicht", komma(a.schaden_dein), delta=delta_alt(a.schaden_dein, a.schaden_alt), delta_color="inverse",
          help=f"Das eingestellte Gewicht ({a.gewicht_regler} % Unterlagen); beste Schwelle.")
m4.metric("Bestes Gewicht", komma(a.schaden_best), delta=delta_alt(a.schaden_best, a.schaden_alt), delta_color="inverse",
          help=f"Das beste Gewicht liegt bei {ev.prozent(a.gewicht_best)} Unterlagen; beste Schwelle.")
st.caption(
    f"Schaden je Lieferung (Einheit: eine unnötig geprüfte Lieferung), jeweils mit der besten Schwelle. Bestes Gewicht: **{ev.prozent(a.gewicht_best)} Unterlagen**. "
    f"Mit der alten Regel (alte Gewichte, alte Schwelle) ist der Schaden {komma(a.schaden_naiv)}, ohne Anpassung {komma(a.schaden_ohne)}."
)

st.plotly_chart(figur_kurve(_kurve(a.unterschied), a), width="stretch", key="bild_kurve")
st.caption(f"Jeder Punkt der Kurve hat die beste Schwelle zu seinem Gewicht. Die senkrechte Achse beginnt bei {komma(C.Y_SCHADEN[0], 2)}, nicht bei 0.")

stand = (a.gewicht_regler, a.unterschied)
if st.button("📄 PDF erstellen", key="pdf_knopf"):
    zeilen = [("Gewicht der Unterlagen (eingestellt)", f"{a.gewicht_regler} %"),
              ("Spielraum Gruppe A / Gruppe B", f"{ev.zahl_kurz(a.spielraum_a)} / {ev.zahl_kurz(a.spielraum_b)}"),
              ("Schaden: Unterlagen streichen", komma(a.schaden_streichen)), ("Schaden: alte Gewichte, neue Schwelle", komma(a.schaden_alt)),
              ("Schaden: eingestelltes Gewicht, neue Schwelle", komma(a.schaden_dein)), ("Schaden: bestes Gewicht, neue Schwelle", komma(a.schaden_best)),
              ("Bestes Gewicht der Unterlagen", ev.prozent(a.gewicht_best)), ("Schaden mit der alten Regel", komma(a.schaden_naiv)),
              ("Schaden ohne Anpassung", komma(a.schaden_ohne))]
    st.session_state["pdf"] = (bericht("Welche Merkmale soll die Regel zählen?", zeilen, [text_verdikt]), stand)
if st.session_state.get("pdf", (None, None))[1] == stand:
    st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="welche-merkmale.pdf", mime="application/pdf", key="pdf_laden")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.markdown("## ❓ Kernfrage: Streichen, umgewichten oder nur die Schwelle neu setzen?")
getattr(st, art_verdikt)(text_verdikt)
st.caption(T.BEDINGUNGEN)

st.markdown("---")

# --- Nachfragen ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Zwei Nachfragen")
with st.expander("Verschieden allein genügt nicht"):
    st.markdown(T.nachfrage_spiegelbild(_spiegelbild()))
with st.expander("Wie typisch ist das?"):
    st.markdown(T.nachfrage_typisch())

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.annahmen(_analyse(C.STANDARD_GEWICHT, C.STANDARD_UNTERSCHIED)))

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
