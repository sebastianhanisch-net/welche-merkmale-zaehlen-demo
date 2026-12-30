# Welche Merkmale soll die Regel zählen? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-welche-merkmale-zaehlen-demo.streamlit.app/)**

Wareneingangsprüfung mit Gegenüber: Eine Lieferung wird geprüft, wenn ihr **Punktwert** die **Schwelle** erreicht. Der Punktwert zählt Punkte aus den **Unterlagen** und aus
**früheren Reklamationen**. Die Lieferanten kennen die Regel und können die Unterlagen ändern, die Reklamationen nicht. Gezeigt wird, ob die Regel die Unterlagen streichen,
ihnen weniger Gewicht geben oder nur die Schwelle neu setzen soll. Alle Zahlen stammen aus einem Beispiel mit Kunstdaten und sind exakt aus Normalverteilungen gerechnet.
Teil der Konzepte-Demos für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.

## Kernfrage

Soll die Regel ein leicht änderbares Merkmal streichen, ihm weniger Gewicht geben oder nur die Schwelle neu setzen?

Im Beispiel ist es schlechter, die änderbaren Unterlagen zu streichen, als nur die Schwelle neu zu setzen; ein anderes Gewicht spart darüber hinaus nur dann etwas, wenn die Lieferanten verschieden viel Spielraum haben: in der Voreinstellung 0,010, wenn eine Gruppe nichts ändern kann 0,027, fast so viel wie die neue Schwelle (0,029). In der Voreinstellung holt die neue Schwelle etwa die Hälfte des Mehrschadens zurück, das neue Gewicht noch ein Zehntel;
der Rest bleibt. Voraussetzungen: Die Lieferanten kennen die Regel; nur die Unterlagen lassen sich ändern; die Kosten je Einheit sind linear und in den zwei Gruppen
verschieden hoch, der Prüfung zu entgehen ist 1 wert; Lieferanten einwandfreier Ware ändern genauso wie Lieferanten fehlerhafter; es ändert sich nur die Angabe, nicht die
Lieferung; die regelsetzende Seite kennt die Verteilung der Spielräume, erkennt aber nicht, wer zu welcher Gruppe gehört; zwei normalverteilte Merkmale; Anteil fehlerhaft 0,2;
Fehlerpreise 3 : 1.

## Modell

- Merkmal 1 „Unterlagen“: einwandfrei normalverteilt um 0, fehlerhaft um 1,6. Merkmal 2 „frühere Reklamationen“: einwandfrei um 0, fehlerhaft um 1,2. Streuung je 1, unabhängig.
  Der Abstand der Klassen in beiden Merkmalen zusammen ist 2.
- Der Punktwert ist die gewichtete Summe der Merkmale. Das **alte Gewicht** (Unterlagen 4/7, in der App „57 %“) und die **alte Schwelle** (1,14 bei Gewichten der Länge 1) sind die
  besten Werte, wenn niemand etwas ändert: Schaden 0,219.
- **Schaden**: eine durchgelassene fehlerhafte Lieferung kostet 3, eine unnötig geprüfte einwandfreie 1; Mittelwert je Lieferung.
- **Spielraum**: Zwei gleich große Gruppen. A kann die Unterlagen um höchstens 1 + h senken, B um höchstens 1 − h (mittlerer Spielraum 1). Wer damit unter die Schwelle kommt,
  ändert und wird nicht geprüft (bei Gleichstand wird geändert). Die Reklamationen ändert niemand.
- **Beste Regel** heißt: beste lineare Regel, gefunden durch Absuchen der Gewichte (0 bis 100 % Unterlagen) und der Schwellen. An den fünf Stufen von h findet ein Gegentest, der
  auch negative Gewichte absucht, nichts Besseres. Andere Regelformen (Zufall, Wechselwirkungen) sind nicht untersucht.
- Formeln im Abschnitt „Mathematische Formulierung“ der App.

## Befunde

Die Zahlen dieser README werden in `tests/test_claims.py` mit eigener Rechnung nachgeprüft.

**Schaden je Lieferung nach Unterschied der Gruppen** („alte Gewichte, neue Schwelle“ und „beste Regel“ mit jeweils bester Schwelle; „Gewicht“ = Anteil der Unterlagen in der
besten Regel; die zwei letzten Spalten: Anteil am Mehrschaden (alte Regel minus ohne Anpassung), den die neue Schwelle und danach das neue Gewicht zurückholen):

| h | Spielraum A / B | alte Regel | alte Gewichte, neue Schwelle | beste Regel | Gewicht | nur Reklamationen | holt Schwelle | holt Gewicht |
|---|---|---|---|---|---|---|---|---|
| 0 | 1 / 1 | 0,307 | 0,219 | 0,219 | 57 % | 0,376 | 100 % | 0 % |
| 0,25 | 1,25 / 0,75 | 0,309 | 0,225 | 0,225 | 56 % | 0,376 | 93 % | 0 % |
| 0,5 | 1,5 / 0,5 | 0,316 | 0,244 | 0,242 | 51 % | 0,376 | 74 % | 2 % |
| 0,75 | 1,75 / 0,25 | 0,327 | 0,275 | 0,264 | 45 % | 0,376 | 48 % | 10 % |
| 1 | 2 / 0 | 0,342 | 0,313 | 0,285 | 38 % | 0,376 | 24 % | 22 % |

* „Nur Reklamationen“ hängt nicht von h ab (die Reklamationen ändert niemand) und ist an allen fünf Stufen schlechter als die neue Schwelle mit dem alten Gewicht.
* Die Spalte „alte Gewichte, neue Schwelle“ ist dieselbe Rechnung wie mit einem einzigen Merkmal und zwei Gruppen mit verschiedenem Spielraum
  ([`ungleich-viel-spielraum-demo`](https://github.com/sebastianhanisch-net/ungleich-viel-spielraum-demo)); neu sind hier das zweite, unveränderbare Merkmal und damit die
  Fragen nach dem Streichen und dem Gewicht.

**Voreinstellung (h = 0,75), je 100 Lieferungen der jeweiligen Art:**

| | alte Regel | neue Schwelle | beste Regel |
|---|---|---|---|
| unnötig geprüfte Einwandfreie | 5 | 15 | 15 |
| durchgelassene Fehlerhafte | 48 | 25 | 24 |

Gegen die neue Schwelle spart das neue Gewicht also rund 1 durchgelassene je 100 Fehlerhafte und weniger als 1 unnötige Prüfung je 100 Einwandfreie. Die beste Regel ist nicht
scharf: Jedes Gewicht zwischen etwa 41 % und 48 % liegt höchstens 0,001 über dem Besten. Unter der besten Regel wird die Gruppe B, die wenig ändern kann, öfter unnötig
geprüft als A: 25 gegen 5 von 100 einwandfreien Lieferungen (mehr dazu in [`wer-traegt-die-last-demo`](https://github.com/sebastianhanisch-net/wer-traegt-die-last-demo)).

**Verschieden allein genügt nicht.** Mit zwei gleich aussagekräftigen Merkmalen (je 1,41), bei denen Gruppe A nur das erste und Gruppe B nur das zweite um bis zu 2 ändern kann,
ist der Schaden ohne Anpassung 0,219, mit der alten Regel 0,431 und mit neuer Schwelle 0,219; ein anderes Gewicht bringt nichts.

**Wie typisch ist das?** Ein festes Raster aus 84 Fällen mit demselben Gesamtabstand der Klassen (7 Verteilungen der Aussagekraft, von Unterlagen 1,88 und Reklamationen 0,68 bis
umgekehrt; h von 0,25 bis 1; Anteil der Gruppe A 25 %, 50 % oder 75 %):

| Zählung im Raster | Ergebnis |
|---|---|
| Unterlagen streichen schlechter als alte Gewichte mit neuer Schwelle | 84 von 84 |
| Unterlagen streichen sogar schlechter als die alte Regel | 63 von 84 |
| Gewinn des besten Gewichts über die neue Schwelle: Median / 90-%-Quantil / Maximum | 0,002 / 0,013 / 0,027 |
| Gewinn über 0,01 | 14 von 84 |

Das Streichen ist also nur in diesem Raster als stets schlechter als die neue Schwelle gezählt; gegen die alte Regel hängt es vom Fall ab. Bei vertauschter Aussagekraft
(Unterlagen 1,2, Reklamationen 1,6, h = 1) ist der Schaden beim Streichen 0,291, mit der alten Regel 0,303 und mit neuer Schwelle 0,275.

## Handbeispiel

Vier Lieferungen (Unterlagen, Reklamationen), geprüft, wenn die gewichtete Summe die Schwelle erreicht: zwei einwandfreie (4, 1) und (3, 2), zwei fehlerhafte (4, 2) und
(6, 1). Die Lieferanten von (3, 2) und (4, 2) können die Unterlagen um bis zu 2 senken, die anderen zwei nichts. Durchgelassen kostet 3, unnötig geprüft 1.

1. Gewichte 1 : 1, Schwelle 5,5, niemand ändert: fehlerfrei.
2. Dieselbe Regel mit Antwort: (4, 2) senkt die Unterlagen und geht durch, Schaden 3.
3. Nur die Schwelle neu: bester Schaden 1 (etwa bei 3,5); keine Schwelle ist fehlerfrei.
4. Gewichte 1 : 3, Schwelle 7,5: fehlerfrei.
5. Nur die Reklamationen: bei jeder Schwelle zwei Fehler, Schaden mindestens 2.

## Ehrliche Grenzen

* Ausgedachte, normalverteilte Daten; genau zwei Merkmale ohne Unter- oder Obergrenze; lineare Regel. Die Zahlen gelten für dieses Beispiel.
* Die Lieferanten kennen die Regel und rechnen fehlerfrei; die regelsetzende Seite kennt die Verteilung der Spielräume genau.
* Merkmal 2 ist ganz unveränderbar. Ändert sich die Lieferung selbst (weniger Reklamationen durch bessere Ware), ist das ein anderes Modell
  ([`schummeln-oder-bessern-demo`](https://github.com/sebastianhanisch-net/schummeln-oder-bessern-demo)).
* Nur die Angaben ändern sich; die Änderungskosten der Lieferanten gehen nicht in den Schaden ein.
* Dass Gewichte bei verschiedenen Personen weniger auf das Fälschbare setzen sollten, ist bekannt (siehe Literatur); hier ist nur die Größe an einem kleinen Beispiel gezeigt.

## Literatur

* E. Rosenfeld, N. Rosenfeld: *One-Shot Strategic Classification Under Unknown Costs*, arXiv 2311.02761v3. Gelesen: Anhang G und Teile von Abschnitt 2 und 3. Proposition G.1
  und Corollary G.2: Bei gemeinsamem und bekanntem größtmöglichem Gewinn urteilt die entsprechend verschobene Regel nach der Antwort wie die alte davor; neue Gewichte bringen dann
  nichts. Die Autoren weisen selbst darauf hin, dass das nichts über die Kosten der Bewerteten sagt.
* D. Björkegren, J. E. Blumenstock, S. Knight: *Manipulation-Proof Machine Learning*, arXiv 2004.03865v1. Gelesen: Teile, darunter S. 12: Leicht änderbare Merkmale bekommen
  weniger Gewicht; ändern alle gleich gut, verschiebt sich das Verhalten nur gleichmäßig (quadratische Kosten, keine Schwelle).
* A. Frankel, N. Kartik: *Improving Information from Manipulable Data*, arXiv 1908.10330v5. Gelesen: Teile, darunter Proposition 2: Bei unbeobachtet verschiedener
  Änderungsfähigkeit sollte man sich darauf festlegen, ein fälschbares Signal weniger stark zu nutzen, als es nachträglich am besten wäre (ein Merkmal, quadratischer Fehler,
  keine Schwelle).

In diesen Arbeiten wollen die Bewerteten möglichst gut abschneiden; hier wollen sie nicht geprüft werden.

## Verwandte Demos

* [`schwelle-mit-antwort-demo`](https://github.com/sebastianhanisch-net/schwelle-mit-antwort-demo): ein Merkmal, alle mit demselben Spielraum.
* [`kontrafaktisch-demo`](https://github.com/sebastianhanisch-net/kontrafaktisch-demo): die billigste Änderung eines einzelnen Falls an einem Modell („Was müsste anders sein?“).
* [`nachtrainieren-mit-antwort-demo`](https://github.com/sebastianhanisch-net/nachtrainieren-mit-antwort-demo): wenn die Regel wiederholt an neuen Daten angepasst wird.

## Bewusst nicht umgesetzt

* Kein Regler für die Aussagekraft der Merkmale und kein zweites änderbares Merkmal: Die Demo hat genau zwei Regler.
* Kein Lernen aus Daten: Gewichte und Schwelle werden direkt gesucht.
* Keine Stichprobe im Bild: Kurve und Kennzahlen sind exakt, ein Zufalls-Seed ist nicht nötig.

## Tests

109 Tests. `tests/test_algorithm.py` rechnet das Handbeispiel nach, `tests/test_oracle_welche_merkmale_zaehlen.py` prüft mit anderen Rechenwegen (lineares Programm je
Lieferung, numerische Integration, Stichprobe mit 200 000 Lieferungen, ein-Merkmal-Formel, Suche über den vollen Kreis), `tests/test_claims.py` die Zahlen dieser README und
der App-Texte. Dazu Verdikte, Randfälle, Presets, AppTest, Layout, Footer, Laufzeit-Importe und `modul_frisch`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `wmz_model.py` | Regel, Antwort und exakte Formeln, Suche nach Schwelle und Gewicht |
| `wmz_evaluation.py` | Kennzahlen und Verdikt |
| `wmz_constants.py`, `wmz_presets.py` | Beispiel, Regler-Werte, Presets, Permalink |
| `wmz_visualization.py`, `wmz_layout.py`, `wmz_pdf_export.py` | Abbildung, fester Kopf, PDF |
| `wmz_texts.py` | längere Texte der App |
| `wmz_rng.py` | SplitMix64, nur für die Stichproben der Tests |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Testbibliotheken |
| `.streamlit/config.toml`, `.github/workflows/tests.yml`, `.gitignore` | Einstellungen und CI |
| `tests/` | siehe oben |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy, SciPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
