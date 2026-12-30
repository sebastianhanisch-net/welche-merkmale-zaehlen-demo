"""Kennzahlen und Verdikte. Das Verdikt ist eine reine Funktion (Art, Text); die App ruft st.<Art>(Text).

Alle Schäden sind Mittelwerte je Lieferung; Einheit ist eine unnötig geprüfte Lieferung."""

from dataclasses import dataclass

import numpy as np

import wmz_constants as C
import wmz_model as M


@dataclass(frozen=True)
class Analysis:
    gewicht_regler: int        # Reglerstellung in Prozent
    gewicht: float             # Anteil der Unterlagen, mit dem gerechnet wird
    unterschied: float         # h
    spielraum_a: float
    spielraum_b: float
    schaden_ohne: float        # ohne Anpassung
    schaden_naiv: float        # alte Gewichte, alte Schwelle
    schaden_alt: float         # alte Gewichte, neue Schwelle
    schaden_dein: float        # eingestelltes Gewicht, neue Schwelle
    schaden_streichen: float   # nur Reklamationen, neue Schwelle
    schaden_best: float        # bestes Gewicht, neue Schwelle
    gewicht_best: float
    unnoetig_a_best: float     # je 100 einwandfreie Lieferungen der Gruppe
    unnoetig_b_best: float


def komma(wert: float, stellen: int = 3) -> str:
    """Zahl mit Dezimalkomma und echtem Minuszeichen."""
    text = f"{wert:.{stellen}f}"
    if text.startswith("-") and float(text) == 0.0:
        text = text[1:]
    return text.replace("-", "−").replace(".", ",")


def prozent(anteil: float) -> str:
    return f"{100 * anteil:.0f} %"


def zahl_kurz(wert: float) -> str:
    """Spielraum ohne unnötige Nullen: 1, 1,5, 1,75."""
    return f"{wert:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def anteil_aus_regler(regler: int) -> float:
    """Die Reglerstellung 57 steht für das alte Gewicht 4/7, jede andere für Prozent / 100."""
    return C.GEWICHT_ALT if regler == C.GEWICHT_ALT_REGLER else regler / 100.0


def spielraeume(h: float):
    """Spielräume (Unterlagen, Reklamationen) der Gruppen A und B."""
    return ((1.0 + h, 0.0), (1.0 - h, 0.0))


def analyse(gewicht_regler: int, h: float) -> Analysis:
    mu = C.MU
    d = spielraeume(h)
    w_alt, t0, ohne = M.regel_ohne_antwort(mu)
    g = anteil_aus_regler(gewicht_regler)
    w_dein = w_alt if gewicht_regler == C.GEWICHT_ALT_REGLER else M.richtung(g)      # derselbe Vektor, damit „dein“ und „alt“ beim Start gleich sind
    _, werte = M.beste_schwelle(np.stack([w_alt, w_dein, M.richtung(0.0)]), mu, d)
    g_best, t_best, v_best = M.bestes_gewicht(mu, d)
    w_best = M.richtung(g_best)
    unnoetig = [float(100 * M.teile(t_best, w_best, mu, (d[i],), (1.0,))[0]) for i in range(2)]
    return Analysis(
        gewicht_regler=gewicht_regler,
        gewicht=g,
        unterschied=h,
        spielraum_a=d[0][0],
        spielraum_b=d[1][0],
        schaden_ohne=ohne,
        schaden_naiv=float(M.schaden(t0, w_alt, mu, d)),
        schaden_alt=float(werte[0]),
        schaden_dein=float(werte[1]),
        schaden_streichen=float(werte[2]),
        schaden_best=v_best,
        gewicht_best=g_best,
        unnoetig_a_best=unnoetig[0],
        unnoetig_b_best=unnoetig[1],
    )


def kurve(h: float) -> dict:
    """Schaden je Lieferung über dem Anteil der Unterlagen (0 bis 100 %), an jedem Punkt mit der besten Schwelle."""
    anteil = np.arange(0, 101) / 100.0
    _, werte = M.beste_schwelle(M.richtung(anteil), C.MU, spielraeume(h))
    return {"anteil": anteil, "schaden": werte}


def spiegelbild() -> dict:
    """Das Gegenbeispiel: beide Merkmale gleich aussagekräftig, A ändert nur Merkmal 1, B nur Merkmal 2."""
    mu, d = C.SPIEGEL_MU, C.SPIEGEL_SPIELRAUM
    w, t0, ohne = M.regel_ohne_antwort(mu)
    _, neu = M.beste_schwelle(w, mu, d)
    _, _, best = M.bestes_gewicht(mu, d)
    return {"ohne": ohne, "naiv": float(M.schaden(t0, w, mu, d)), "neu": float(neu[0]), "best": best}


def gewinn_gewicht(a: Analysis) -> float:
    """Was das beste Gewicht über die neue Schwelle hinaus spart."""
    return a.schaden_alt - a.schaden_best


def verdict_gewicht(a: Analysis) -> tuple[str, str]:
    """Zwei Sätze: Streichen gegen neue Schwelle, dann was ein anderes Gewicht darüber hinaus bringt."""
    erster = (
        "**Die Unterlagen zu streichen ist hier schlechter, als nur die Schwelle neu zu setzen:** "
        f"Schaden {komma(a.schaden_streichen)} statt {komma(a.schaden_alt)} (alte Gewichte, beste Schwelle)."
    )
    gewinn = gewinn_gewicht(a)
    if gewinn < C.NICHTS_GRENZE:
        return "info", (
            f"{erster} **Ein anderes Gewicht bringt hier praktisch nichts:** Das beste Gewicht spart weniger als "
            f"{komma(C.NICHTS_GRENZE)} gegenüber dem alten."
        )
    schwelle = a.schaden_naiv - a.schaden_alt
    return "success", (
        f"{erster} **Ein anderes Gewicht spart darüber hinaus {komma(gewinn)}** ({komma(a.schaden_alt)} → {komma(a.schaden_best)}); "
        f"die neue Schwelle spart gegenüber der alten {komma(schwelle)}, also das {komma(schwelle / gewinn, 1)}-Fache."
    )
