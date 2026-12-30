"""Plotly-Abbildung: Schaden je Lieferung über dem Gewicht der Unterlagen, mit Marken und zwei Vergleichslinien. Achsen fest."""

import plotly.graph_objects as go

import wmz_constants as C


def figur_kurve(kurve, a, hoehe=460):
    """`kurve`: {"anteil", "schaden"}; `a`: Analysis (Marken und Vergleichslinien)."""
    fig = go.Figure()
    x = [100 * g for g in kurve["anteil"]]
    fig.add_trace(go.Scatter(x=x, y=list(kurve["schaden"]), mode="lines", name="mit bester Schwelle", line=dict(color=C.FARBE_KURVE, width=3)))
    for name, wert, farbe, strich in (("alte Regel", a.schaden_naiv, C.FARBE_NAIV, "dot"), ("ohne Anpassung", a.schaden_ohne, C.FARBE_OHNE, "dash")):
        fig.add_trace(go.Scatter(x=[0, 100], y=[wert, wert], mode="lines", name=name, line=dict(color=farbe, width=2, dash=strich), showlegend=False))
    marken = (
        ("Unterlagen gestrichen", 0.0, a.schaden_streichen, C.FARBE_STREICHEN, "square", 13),
        ("altes Gewicht", 100 * C.GEWICHT_ALT, a.schaden_alt, C.FARBE_ALT, "circle-open", 17),
        ("bestes Gewicht", 100 * a.gewicht_best, a.schaden_best, C.FARBE_BEST, "star", 15),
        ("Ihr Gewicht", 100 * a.gewicht, a.schaden_dein, C.FARBE_DEIN, "diamond", 11),
    )
    for name, gx, gy, farbe, symbol, groesse in marken:
        fig.add_trace(go.Scatter(x=[gx], y=[gy], mode="markers", name=name,
                                 marker=dict(size=groesse, color=farbe, symbol=symbol, line=dict(width=2, color=farbe))))
    # Beschriftungen als Anmerkungen: über der Linie der alten Regel, unter der Linie ohne Anpassung (die Kurve liegt nie darunter).
    fig.add_annotation(x=55, y=a.schaden_naiv, text="alte Regel (alte Schwelle)", showarrow=False, yanchor="bottom", font=dict(color=C.FARBE_NAIV))
    fig.add_annotation(x=80, y=a.schaden_ohne, text="ohne Anpassung", showarrow=False, yanchor="top", font=dict(color=C.FARBE_OHNE))
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=60, b=10), plot_bgcolor="rgba(0,0,0,0)", hovermode=False, separators=",.",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(title_text="Gewicht der Unterlagen (0 % = nur Reklamationen)", range=[-3, 103], dtick=10, ticksuffix=" %", fixedrange=True, zeroline=False)
    fig.update_yaxes(title_text="Schaden je Lieferung", range=list(C.Y_SCHADEN), fixedrange=True, zeroline=False)
    return fig
