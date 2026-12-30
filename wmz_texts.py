"""Längere Texte der App (Einleitung, Ablauf, Grenzen, Formeln)."""

import wmz_constants as C
import wmz_evaluation as ev

NACHBAR_BILLIGSTER_WEG = "https://sebastianhanisch-kontrafaktisch-demo.streamlit.app"

INTRO = """
Im Wareneingang wird eine Lieferung geprüft, wenn ihr **Punktwert** die **Schwelle** erreicht. Er zählt Punkte aus den **Unterlagen** und aus **früheren Reklamationen**.
Die Lieferanten kennen die Regel und können ihre **Unterlagen ändern**, die Reklamationen nicht. Soll die Regel die Unterlagen **streichen**, ihnen **weniger Gewicht**
geben oder nur die **Schwelle** neu setzen?

Weiter unten: die **Kernfrage**, zwei **Nachfragen**, **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""

SO_FUNKTIONIERT = f"""
1. Jede Lieferung hat zwei Werte: Punkte aus den **Unterlagen** und Punkte aus **früheren Reklamationen**. Einwandfreie Lieferungen liegen bei beiden im Mittel bei 0,
   fehlerhafte im Mittel bei 1,6 (Unterlagen) und 1,2 (Reklamationen), Streuung je 1 (Kunstdaten).
2. Der **Punktwert** ist die gewichtete Summe beider Werte. Geprüft wird ab der Schwelle. Das **alte Gewicht** ({C.GEWICHT_ALT_REGLER} % Unterlagen) und die
   **alte Schwelle** sind die besten, wenn niemand etwas ändert.
3. Die Lieferanten wollen nicht geprüft werden. Wer mit geänderten Unterlagen unter die Schwelle kommt, tut es. Es gibt zwei gleich große Gruppen: **A** kann die
   Unterlagen um höchstens 1 + h senken, **B** um höchstens 1 − h. Lieferanten einwandfreier Ware ändern genauso wie Lieferanten fehlerhafter, die Ware bleibt dieselbe.
4. **Schaden** je Lieferung: Eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1. Von 100 Lieferungen sind im Mittel 20 fehlerhaft.
5. Geändert werden können hier nur die Unterlagen; zählt die Regel sie nicht, ändert niemand. Wie man für einen einzelnen Fall den billigsten Weg findet,
   zeigt die Demo [Was müsste anders sein?]({NACHBAR_BILLIGSTER_WEG}).
"""

BEDINGUNGEN = (
    "Gilt für dieses Beispiel: Die Lieferanten kennen die Regel, ändern nur die Unterlagen (nicht die Reklamationen und nicht die Ware); die regelsetzende Seite "
    "kennt die Verteilung der Spielräume, erkennt aber keine Gruppe; verglichen werden lineare Regeln mit einem Gewicht und einer Schwelle."
)


def nachfrage_spiegelbild(s: dict) -> str:
    return (
        "Beide Merkmale sind hier gleich aussagekräftig. Gruppe A kann nur das erste, Gruppe B nur das zweite um bis zu 2 senken: Die Lieferanten sind sehr "
        f"verschieden, aber spiegelbildlich. Ohne Anpassung ist der Schaden {ev.komma(s['ohne'])}, mit der alten Regel {ev.komma(s['naiv'])}, mit neuer Schwelle "
        f"{ev.komma(s['neu'])}. Ein anderes Gewicht bringt hier nichts (bestes: {ev.komma(s['best'])}). Verschiedene Gruppen allein genügen also nicht: Hier, mit "
        "gleich aussagekräftigen Merkmalen und spiegelbildlichen Gruppen, bringt kein anderes Gewicht etwas."
    )


def nachfrage_typisch() -> str:
    r = C.RASTER
    return (
        f"Ein festes Raster aus {r['faelle']} Fällen mit demselben Gesamtabstand der Klassen (7 Verteilungen der Aussagekraft, von Unterlagen 1,88 und Reklamationen "
        "0,68 bis umgekehrt; h von 0,25 bis 1; Anteil der Gruppe A 25 %, 50 % oder 75 %):\n\n"
        f"* Die Unterlagen zu streichen ist in **{r['streichen_schlechter']} von {r['faelle']}** Fällen schlechter als die neue Schwelle mit dem alten Gewicht. "
        "Das ist nur in diesem Raster gezählt, kein allgemeiner Satz.\n"
        f"* Streichen ist sogar schlechter als die alte Regel in {r['streichen_schlechter_als_naiv']} von {r['faelle']} Fällen.\n"
        f"* Das beste Gewicht spart gegenüber der neuen Schwelle im Median {ev.komma(r['gewinn_median'])}, "
        f"höchstens {ev.komma(r['gewinn_max'])}; mehr als 0,01 in {r['gewinn_ueber_001']} von {r['faelle']} Fällen.\n\n"
        "Die Zählungen werden in `tests/test_claims.py` nachgerechnet."
    )


def annahmen(standard: ev.Analysis) -> str:
    return f"""
| Annahme | Was passiert, wenn sie nicht gilt | Dazu |
|---|---|---|
| **Die Reklamationen kann niemand ändern, und nur die Angabe ändert sich, nicht die Ware** | Wird die Ware selbst besser, ist das eine andere Rechnung. | [Schummeln oder wirklich besser werden](https://sebastianhanisch-schummeln-oder-bessern-demo.streamlit.app) |
| **Zwei Merkmale und Gruppen mit verschiedenem Spielraum** | Mit einem Merkmal ohne Untergrenze und demselben, bekannten Spielraum für alle stellt die um den Spielraum gesenkte Schwelle die Prüfungen ohne Anpassung wieder her. | [Die Schwelle verschieben](https://sebastianhanisch-schwelle-mit-antwort-demo.streamlit.app) |
| **Die Lieferanten kennen die Regel und rechnen fehlerfrei** | Hier nicht betrachtet. | – |
| **Die regelsetzende Seite kennt die Verteilung der Spielräume genau** | Fehlschätzungen sind hier nicht gerechnet. | [Nicht alle haben gleich viel Spielraum](https://sebastianhanisch-ungleich-viel-spielraum-demo.streamlit.app) |
| **Gezählt werden nur die zwei Arten von Fehlern** | Die Gruppe B, die wenig ändern kann, wird in der Voreinstellung unter der besten Regel öfter unnötig geprüft als A: {ev.komma(standard.unnoetig_b_best, 0)} gegen {ev.komma(standard.unnoetig_a_best, 0)} von 100 einwandfreien Lieferungen. | [Wer trägt die Last?](https://sebastianhanisch-wer-traegt-die-last-demo.streamlit.app) |
| **Nur lineare Regeln mit einem Gewicht und einer Schwelle** | Zufall in der Regel oder Wechselwirkungen der Merkmale sind nicht untersucht. | – |
| **Der Aufwand der Lieferanten zählt nicht zum Schaden** | Was die Änderungen die Lieferanten kosten, steht nicht in den Zahlen. | – |
| **Ausgedachte, normalverteilte Daten mit genau zwei Merkmalen** | Die Zahlen gelten für dieses Beispiel; die Merkmale haben keine Unter- oder Obergrenze. | – |
"""


FORMELN = r"""
**Lesehilfe.** Gegeben sind die Verteilung der zwei Merkmale je Art der Lieferung, der Anteil fehlerhafter Lieferungen, zwei Fehlerpreise und der Spielraum je Gruppe.
Gesucht sind das Gewicht der Unterlagen und die Schwelle mit dem kleinsten Schaden.

| Symbol | Bedeutung |
|---|---|
| $x = (x_1, x_2)$ | Punkte aus Unterlagen und aus Reklamationen |
| $w = (w_1, w_2)$ | Gewichte der Regel, Länge 1; $g = w_1 / (w_1 + w_2)$ ist der Anteil der Unterlagen |
| $t$ | Schwelle |
| $h$ | wie verschieden die Lieferanten sind; Spielraum der Gruppe A: $s_A = 1 + h$, der Gruppe B: $s_B = 1 - h$ |
| $r_j = w_1\, s_j$ | so weit senkt die Gruppe $j$ den Punktwert höchstens |
| $\mu = (1{,}6;\ 1{,}2)$ | Mittel der Merkmale fehlerhafter Lieferungen (einwandfreie: 0) |
| $\pi = 0{,}2$ | Anteil fehlerhafter Lieferungen |
| $c_F = 3$, $c_E = 1$ | Preis „fehlerhaft durchgelassen“ und „unnötig geprüft“ |
| $\Phi$ | Verteilungsfunktion der Standardnormalverteilung |

Der Punktwert $z = w \cdot x$ ist normalverteilt mit Streuung 1 um 0 (einwandfrei) bzw. um $a = w \cdot \mu$ (fehlerhaft). Eine Lieferung der Gruppe $j$ ändert ihre Unterlagen,
wenn $t \le z \le t + r_j$, und wird sonst ab $z \ge t$ geprüft; geprüft wird also genau, wer über $t + r_j$ liegt (bei Gleichstand wird geändert, bei stetigen
Verteilungen ohne Einfluss).

$$\text{Schaden}(w, t) = c_F\,\pi \sum_{j \in \{A, B\}} \tfrac12\,\Phi(t + r_j - a) \;+\; c_E\,(1-\pi) \sum_{j \in \{A, B\}} \tfrac12\,\bigl(1 - \Phi(t + r_j)\bigr)$$

$$\text{beste Regel: } \min_{0 \le g \le 1}\ \min_{t}\ \text{Schaden}(w(g), t)$$

**Alte Regel:** $g = \mu_1 / (\mu_1 + \mu_2) = 4/7$ und $t_0 = \tfrac{\|\mu\|}{2} + \tfrac{1}{\|\mu\|}\ln\tfrac{c_E\,(1-\pi)}{c_F\,\pi} \approx 1{,}14$ mit $\|\mu\| = 2$.
**Ohne Anpassung** ändert niemand etwas: Schaden bei der alten Regel.

**Suche.** Das Gewicht wird in ganzen Prozent und danach in Schritten von 0,01 Prozentpunkten abgesucht, die Schwelle auf einem Raster; „beste“ heißt: beste lineare
Regel mit nicht negativen Gewichten. Ein Gegentest sucht an allen fünf Stufen von $h$ auch negative Gewichte ab und findet nichts Besseres.

**Literatur.** E. Rosenfeld, N. Rosenfeld, *One-Shot Strategic Classification Under Unknown Costs*, arXiv 2311.02761v3, Proposition G.1 und Corollary G.2: Bei einem gemeinsamen
und bekannten größtmöglichen Gewinn gibt die entsprechend verschobene Regel nach der Antwort dieselben Urteile wie die alte davor. Gleich viel ändern zu können macht
neue Gewichte also überflüssig. D. Björkegren, J. E. Blumenstock, S. Knight, *Manipulation-Proof Machine Learning*, arXiv 2004.03865v1, S. 12: Leicht änderbare Merkmale
bekommen weniger Gewicht; ändern alle gleich gut, verschiebt sich das Verhalten nur gleichmäßig (quadratische Kosten, keine Schwelle). A. Frankel, N. Kartik,
*Improving Information from Manipulable Data*, arXiv 1908.10330v5, Proposition 2: Bei unbeobachtet verschiedener Änderungsfähigkeit sollte man sich darauf festlegen, ein fälschbares Signal
weniger stark zu nutzen, als es nachträglich am besten wäre (ein Merkmal, quadratischer Fehler, keine Schwelle). In diesen Arbeiten wollen die Bewerteten möglichst gut
abschneiden; hier wollen sie nicht geprüft werden.
"""
