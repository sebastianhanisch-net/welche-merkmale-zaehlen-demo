"""Feste Annahmen des Beispiels, Regler-Werte, Farben, Presets und die festen Zählungen aus dem Raster."""

# Beispiel (Kunstdaten): zwei Merkmale, je Gruppe normalverteilt mit Streuung 1, unabhängig.
# Merkmal 1 „Unterlagen“ (änderbar), Merkmal 2 „frühere Reklamationen“ (nicht änderbar).
MU = (1.6, 1.2)            # Mittel fehlerhafter Lieferungen; einwandfreie: (0, 0)
ANTEIL_FEHLERHAFT = 0.2
PREIS_VERPASST = 3.0       # eine fehlerhafte Lieferung wird durchgelassen
PREIS_UNNOETIG = 1.0       # eine einwandfreie Lieferung wird geprüft
ANTEIL_GRUPPEN = (0.5, 0.5)

GEWICHT_MIN, GEWICHT_MAX = 0, 100                 # Gewicht der Unterlagen im Punktwert in ganzen Prozent
GEWICHT_ALT_REGLER = 57                           # Reglerstellung, die für das alte Gewicht steht ...
GEWICHT_ALT = 4.0 / 7.0                           # ... und intern genau 4/7 bedeutet (MU[0] / (MU[0] + MU[1]))
UNTERSCHIEDE = (0.0, 0.25, 0.5, 0.75, 1.0)        # h: A ändert um bis zu 1 + h, B um bis zu 1 - h
STANDARD_UNTERSCHIED = 0.75
STANDARD_GEWICHT = GEWICHT_ALT_REGLER

Y_SCHADEN = (0.19, 0.44)                          # feste Achse des Bilds (alle Kurven liegen darin)
NICHTS_GRENZE = 0.001                             # kleinerer Gewinn des neuen Gewichts gilt als „praktisch nichts“

FARBE_KURVE = "#2f9c8f"
FARBE_NAIV = "#d9730d"
FARBE_OHNE = "#8a8a8a"
FARBE_STREICHEN = "#d9730d"
FARBE_ALT = "#3b7fc4"
FARBE_BEST = "#b0469b"
FARBE_DEIN = "#2f9c8f"

# Spiegelbildliches Gegenbeispiel (beide Merkmale gleich aussagekräftig, A ändert nur Merkmal 1, B nur Merkmal 2)
SPIEGEL_MU = (2.0 ** 0.5, 2.0 ** 0.5)
SPIEGEL_SPIELRAUM = ((2.0, 0.0), (0.0, 2.0))

# Raster der 84 Instanzen (fest, nachgerechnet in tests/test_claims.py)
RASTER_WINKEL = (20, 30, 37, 45, 53, 60, 70)      # Aussagekraft: Unterlagen 2·cos, Reklamationen 2·sin
RASTER_H = (0.25, 0.5, 0.75, 1.0)
RASTER_ANTEIL_A = (0.25, 0.5, 0.75)
RASTER = {
    "faelle": 84,
    "streichen_schlechter": 84,
    "streichen_schlechter_als_naiv": 63,
    "gewinn_median": 0.002,
    "gewinn_q90": 0.013,
    "gewinn_max": 0.027,
    "gewinn_ueber_001": 14,
}

PRESETS = {
    "Alle gleich": {"gewicht": GEWICHT_ALT_REGLER, "unterschied": 0.0},
    "Verschiedene Lieferanten": {"gewicht": GEWICHT_ALT_REGLER, "unterschied": 0.75},
    "B kann nichts ändern": {"gewicht": GEWICHT_ALT_REGLER, "unterschied": 1.0},
}
STANDARD_PRESET = "Verschiedene Lieferanten"
PRESET_HELP = {
    "Alle gleich": "A und B können die Unterlagen um bis zu 1 senken: Die neue Schwelle genügt, Schaden 0,219 wie ohne Anpassung.",
    "Verschiedene Lieferanten": "A bis 1,75, B bis 0,25: neue Schwelle 0,275, bestes Gewicht 0,264, Unterlagen streichen 0,376.",
    "B kann nichts ändern": "A bis 2, B gar nicht: neue Schwelle 0,313, bestes Gewicht 0,285, Unterlagen streichen 0,376.",
}
