"""Plotly-Abbildungen: je Welt eine Fortschrittskurve, ein Punktebild über alle 100 Läufe. Achsen gesperrt (Touch-Geräte)."""

import plotly.graph_objects as go

import nsc_constants as C

FARBE = {"treppe": C.COLOR_TREPPE, "ziel": C.COLOR_ZIEL}


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", separators=",.")
    return lock_axes(fig)


def build_fortschritt(welt: str, verlaeufe):
    """Fortschritt je Generation: Welt farbig, Schatten grau. Jede Welt hat ihre eigene, feste y-Achse."""
    xs = list(range(1, len(verlaeufe.welt) + 1))
    wort = "Stufe" if welt == "treppe" else "Treffer"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=verlaeufe.schatten, mode="lines", name="Schatten", line=dict(color=C.COLOR_SCHATTEN, width=1.5),
                             hovertemplate="Generation %{x}: " + wort + " %{y}<extra>Schatten</extra>"))
    fig.add_trace(go.Scatter(x=xs, y=verlaeufe.welt, mode="lines", name="mit Auslese", line=dict(color=FARBE[welt], width=2.5),
                             hovertemplate="Generation %{x}: " + wort + " %{y}<extra>mit Auslese</extra>"))
    if welt == "ziel":
        fig.add_trace(go.Scatter(x=[xs[0], xs[-1]], y=[32, 32], mode="lines", name="32 = alle Treffer", hoverinfo="skip",
                                 line=dict(color=C.COLOR_ZIEL, width=1, dash="dot")))
    fig.update_xaxes(title_text="Generation")
    fig.update_yaxes(title_text="höchste Stufe" if welt == "treppe" else "Treffer des Besten", range=list(C.Y_TREPPE if welt == "treppe" else C.Y_ZIEL))
    fig.update_layout(legend=dict(orientation="h", y=1.12, x=0))
    return _base(fig, 300)


def build_punkte(differenzen: dict, lauf: int):
    """Alle 100 Läufe als Punkte „Welt minus Schatten“; beide Welten auf derselben Achse, der gewählte Lauf groß."""
    fig = go.Figure()
    for zeile, welt in enumerate(("ziel", "treppe")):
        werte = differenzen[welt]
        # feste Streuung in der Höhe nach Laufnummer, damit gleiche Werte nicht aufeinander liegen
        ys = [zeile + ((i * 37) % 21 - 10) / 34 for i in range(len(werte))]
        farben = [FARBE[welt] if d > 0 else C.COLOR_UNTER for d in werte]
        fig.add_trace(go.Scatter(x=werte, y=ys, mode="markers", name=C.WELT_NAMEN[welt], marker=dict(size=8, color=farben),
                                 customdata=list(range(1, len(werte) + 1)), hovertemplate="Lauf %{customdata}: %{x:.3f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[werte[lauf - 1]], y=[ys[lauf - 1]], mode="markers", name=f"Lauf {lauf}", hoverinfo="skip",
                                 marker=dict(size=18, color=FARBE[welt], line=dict(width=2.5, color="#808080"))))
    fig.add_vline(x=0, line=dict(color="#808080", width=2))
    fig.add_annotation(x=0, xref="x", y=1.0, yref="paper", text="so viel wie der Schatten", showarrow=False, yanchor="bottom", font=dict(size=12))
    fig.update_yaxes(tickvals=[0, 1], ticktext=[C.WELT_NAMEN["ziel"], C.WELT_NAMEN["treppe"]], range=[-0.55, 1.55], showgrid=False, zeroline=False)
    fig.update_xaxes(title_text="Maß der Welt minus Maß ihres Schattens", zeroline=False)
    fig.update_layout(showlegend=False)
    fig = _base(fig, 280)
    fig.update_layout(margin=dict(t=30))        # Platz für die Beschriftung der Nulllinie
    return fig
