"""Dashboard Dash : NVDA et MSFT face au S&P 500."""

from __future__ import annotations

import itertools
import logging
import math
import sys
from datetime import date, timedelta

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import (
    align_three_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)
from src.data.fetcher import fetch_all_series, load_sample_csv

ASSET_A = "NVDA"
ASSET_B = "MSFT"
BENCHMARK = "^GSPC"
LABELS = {ASSET_A: "NVIDIA (NVDA)", ASSET_B: "Microsoft (MSFT)", BENCHMARK: "S&P 500"}
COLORS = {
    ASSET_A: "#10b981",  # Vert émeraude
    ASSET_B: "#3b82f6",  # Bleu
    BENCHMARK: "#ef4444",  # Rouge vif
}
PERIODS = {"1M": 30, "3M": 91, "6M": 182, "1A": 365}
TRADING_DAYS = 252

# Styles globaux (Dark Theme avec textes éclaircis)
BG_MAIN = "#0d1117"
BG_CARD = "#161b22"
BORDER_COLOR = "#30363d"
TEXT_MAIN = "#ffffff"
TEXT_MUTED = "#cbd5e1"

PAGE_STYLE = {
    "backgroundColor": BG_MAIN,
    "color": TEXT_MAIN,
    "minHeight": "100vh",
    "padding": "32px 24px",
    "fontFamily": "'Inter', 'Segoe UI', Roboto, sans-serif",
}

CONTAINER_STYLE = {
    "maxWidth": "1180px",
    "margin": "0 auto",
}

CARD_STYLE = {
    "backgroundColor": BG_CARD,
    "border": f"1px solid {BORDER_COLOR}",
    "borderRadius": "12px",
    "padding": "20px 24px",
}

CONTROLS_STYLE = {
    **CARD_STYLE,
    "display": "flex",
    "flexWrap": "wrap",
    "gap": "40px",
    "alignItems": "center",
    "marginBottom": "20px",
    "padding": "16px 24px",
}

KPI_GRID_STYLE = {
    "display": "grid",
    "gridTemplateColumns": "repeat(auto-fit, minmax(260px, 1fr))",
    "gap": "20px",
    "marginTop": "20px",
}

logger = logging.getLogger(__name__)


def load_data(use_sample: bool = False) -> tuple[dict, str]:
    """Charge les données live (Yahoo Finance), sinon l'échantillon hors ligne."""
    if not use_sample:
        try:
            data = fetch_all_series((ASSET_A, ASSET_B, BENCHMARK))
        except (OSError, ValueError, KeyError) as exc:  # réseau, format inattendu
            logger.warning("Yahoo Finance indisponible : %s", exc)
        else:
            if all(data.get(t) for t in (ASSET_A, ASSET_B, BENCHMARK)):
                return data, "live"
            logger.warning("Yahoo Finance a renvoyé des séries vides.")
    return load_sample_csv(), "sample"


def filter_period(rows: list[dict], days: int) -> list[dict]:
    """Garde les lignes des `days` derniers jours calendaires (par rapport à la dernière date)."""
    if not rows:
        return []
    last = date.fromisoformat(rows[-1]["date"])
    start = (last - timedelta(days=days)).isoformat()
    return [row for row in rows if row["date"] >= start]


def annualized_volatility(rows: list[dict]) -> float | None:
    """Volatilité annualisée (%) des rendements journaliers, None si < 3 points."""
    if len(rows) < 3:
        return None
    closes = [float(row["close"]) for row in rows]
    returns = [b / a - 1 for a, b in itertools.pairwise(closes)]
    mean = sum(returns) / len(returns)
    var = sum((r - mean) ** 2 for r in returns) / (len(returns) - 1)
    return math.sqrt(var) * math.sqrt(TRADING_DAYS) * 100


def build_view(data: dict, period: str, metric: str) -> tuple[go.Figure, list, str]:
    """Construit le graphique, les KPI et un éventuel message d'erreur."""
    fig = go.Figure()
    missing = [t for t in (ASSET_A, ASSET_B, BENCHMARK) if not data.get(t)]
    if missing:
        return fig, [], f"Données indisponibles pour : {', '.join(missing)}."

    a, b, bench = align_three_series(data[ASSET_A], data[ASSET_B], data[BENCHMARK])
    days = PERIODS.get(period, 365)
    a, b, bench = (
        filter_period(a, days),
        filter_period(b, days),
        filter_period(bench, days),
    )
    if len(bench) < 2:
        return (
            fig,
            [],
            "Pas assez de dates communes aux trois séries sur cette période.",
        )

    series = {ASSET_A: a, ASSET_B: b, BENCHMARK: bench}
    base = {t: calculate_base_100(rows) for t, rows in series.items()}
    dates = [p["date"] for p in base[BENCHMARK]]

    if metric == "gap":
        for t in (ASSET_A, ASSET_B):
            gap = [x["value"] - y["value"] for x, y in zip(base[t], base[BENCHMARK])]
            fig.add_trace(
                go.Scatter(
                    x=dates,
                    y=gap,
                    name=f"{LABELS[t]} - S&P 500",
                    line={"color": COLORS[t], "width": 2.5},
                )
            )
        fig.add_hline(y=0, line_dash="dot", line_color=TEXT_MUTED)
        y_title = "Écart de performance (pts de base 100)"
    else:
        for t, points in base.items():
            fig.add_trace(
                go.Scatter(
                    x=dates,
                    y=[p["value"] for p in points],
                    name=LABELS[t],
                    line={
                        "color": COLORS[t],
                        "width": 2.5 if t != BENCHMARK else 2,
                        "dash": "solid" if t != BENCHMARK else "dash",
                    },
                )
            )
        fig.add_hline(y=100, line_dash="dot", line_color=BORDER_COLOR)
        y_title = "Base 100"

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font={"color": TEXT_MAIN, "family": "'Inter', 'Segoe UI', sans-serif"},
        xaxis={
            "title": "Date",
            "gridcolor": "#21262d",
            "zerolinecolor": BORDER_COLOR,
        },
        yaxis={
            "title": y_title,
            "gridcolor": "#21262d",
            "zerolinecolor": BORDER_COLOR,
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": TEXT_MAIN},
        },
        hovermode="x unified",
        margin={"t": 40, "l": 50, "r": 20, "b": 40},
    )

    returns = {t: calculate_period_return(rows) for t, rows in series.items()}
    kpis = []
    for t, rows in series.items():
        vol = annualized_volatility(rows)
        ret_val = returns[t]
        ret_color = "#4ade80" if ret_val >= 0 else "#f87171"

        lines = [
            html.Div(
                LABELS[t],
                style={
                    "fontSize": "14px",
                    "fontWeight": "600",
                    "color": COLORS[t],
                    "marginBottom": "10px",
                    "textTransform": "uppercase",
                    "letterSpacing": "0.05em",
                },
            ),
            html.Div(
                f"{ret_val:+.2f} %",
                style={
                    "fontSize": "28px",
                    "fontWeight": "700",
                    "color": ret_color,
                    "marginBottom": "12px",
                },
            ),
            html.Div(
                f"Volatilité annualisée : {vol:.1f} %"
                if vol is not None
                else "Volatilité : n/d",
                style={"fontSize": "14px", "color": TEXT_MUTED, "marginBottom": "4px"},
            ),
        ]
        if t != BENCHMARK:
            rel = calculate_relative_performance(ret_val, returns[BENCHMARK])
            rel_color = "#4ade80" if rel >= 0 else "#f87171"
            lines.append(
                html.Div(
                    [
                        html.Span("Vs S&P 500 : ", style={"color": TEXT_MUTED}),
                        html.Span(
                            f"{rel:+.2f} pts",
                            style={"color": rel_color, "fontWeight": "600"},
                        ),
                    ],
                    style={"fontSize": "14px"},
                )
            )
        kpis.append(
            html.Div(
                lines,
                className="kpi",
                style={**CARD_STYLE, "borderTop": f"3px solid {COLORS[t]}"},
            )
        )
    return fig, kpis, ""


def create_app(data: dict, source: str) -> Dash:
    """Crée l'application Dash à partir de données déjà chargées."""
    app = Dash(__name__, title="MarketPulse")
    if source == "live":
        banner_text = "LIVE — Source : Yahoo Finance (cours de clôture ajustés, fréquence journalière)"
        banner_style = {
            "backgroundColor": "rgba(16, 185, 129, 0.15)",
            "color": "#6ee7b7",
            "border": "1px solid rgba(16, 185, 129, 0.4)",
            "borderRadius": "8px",
            "padding": "10px 14px",
            "fontSize": "13px",
            "marginBottom": "20px",
        }
    else:
        banner_text = (
            "ATTENTION — Données d'échantillon FICTIVES (hors ligne). "
            "Yahoo Finance est indisponible ou le mode --sample est activé."
        )
        banner_style = {
            "backgroundColor": "rgba(245, 158, 11, 0.15)",
            "color": "#fcd34d",
            "border": "1px solid rgba(245, 158, 11, 0.4)",
            "borderRadius": "8px",
            "padding": "10px 14px",
            "fontSize": "13px",
            "marginBottom": "20px",
        }

    app.layout = html.Div(
        style=PAGE_STYLE,
        children=[
            html.Div(
                style=CONTAINER_STYLE,
                children=[
                    html.Div(
                        style={"marginBottom": "20px"},
                        children=[
                            html.H1(
                                "MarketPulse",
                                style={
                                    "margin": "0 0 6px 0",
                                    "fontSize": "32px",
                                    "fontWeight": "700",
                                    "letterSpacing": "-0.02em",
                                    "color": TEXT_MAIN,
                                },
                            ),
                            html.P(
                                "Performance comparée de NVIDIA (NVDA) et Microsoft (MSFT) face au S&P 500",
                                style={
                                    "margin": "0",
                                    "color": TEXT_MUTED,
                                    "fontSize": "15px",
                                },
                            ),
                        ],
                    ),
                    html.Div(banner_text, id="source-banner", style=banner_style),
                    html.Div(
                        style=CONTROLS_STYLE,
                        children=[
                            html.Div(
                                [
                                    html.Label(
                                        "Période",
                                        style={
                                            "display": "block",
                                            "fontSize": "12px",
                                            "fontWeight": "600",
                                            "color": TEXT_MUTED,
                                            "textTransform": "uppercase",
                                            "marginBottom": "8px",
                                        },
                                    ),
                                    dcc.RadioItems(
                                        id="period",
                                        options=list(PERIODS),
                                        value="1A",
                                        inline=True,
                                        labelStyle={
                                            "marginRight": "16px",
                                            "cursor": "pointer",
                                            "color": TEXT_MAIN,
                                        },
                                    ),
                                ]
                            ),
                            html.Div(
                                [
                                    html.Label(
                                        "Indicateur",
                                        style={
                                            "display": "block",
                                            "fontSize": "12px",
                                            "fontWeight": "600",
                                            "color": TEXT_MUTED,
                                            "textTransform": "uppercase",
                                            "marginBottom": "8px",
                                        },
                                    ),
                                    dcc.RadioItems(
                                        id="metric",
                                        options=[
                                            {"label": "Base 100", "value": "base100"},
                                            {
                                                "label": "Écart vs S&P 500",
                                                "value": "gap",
                                            },
                                        ],
                                        value="base100",
                                        inline=True,
                                        labelStyle={
                                            "marginRight": "16px",
                                            "cursor": "pointer",
                                            "color": TEXT_MAIN,
                                        },
                                    ),
                                ]
                            ),
                        ],
                    ),
                    html.P(
                        id="error-message",
                        style={"color": "#f87171", "margin": "0 0 12px 0"},
                    ),
                    html.Div(
                        style=CARD_STYLE,
                        children=[dcc.Graph(id="chart")],
                    ),
                    html.Div(id="kpis", style=KPI_GRID_STYLE),
                ],
            )
        ],
    )

    @app.callback(
        Output("chart", "figure"),
        Output("kpis", "children"),
        Output("error-message", "children"),
        Input("period", "value"),
        Input("metric", "value"),
    )
    def update(period, metric):
        return build_view(data, period, metric)

    return app


def main() -> None:
    data, source = load_data(use_sample="--sample" in sys.argv)
    create_app(data, source).run(host="0.0.0.0", port=8050, debug=False)


if __name__ == "__main__":
    main()
