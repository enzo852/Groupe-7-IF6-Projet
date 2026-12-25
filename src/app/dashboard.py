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
PERIODS = {"1M": 30, "3M": 91, "6M": 182, "1A": 365}
TRADING_DAYS = 252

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
            fig.add_trace(go.Scatter(x=dates, y=gap, name=f"{LABELS[t]} - S&P 500"))
        fig.add_hline(y=0, line_dash="dot")
        y_title = "Écart de performance (points de base 100)"
    else:
        for t, points in base.items():
            fig.add_trace(
                go.Scatter(x=dates, y=[p["value"] for p in points], name=LABELS[t])
            )
        y_title = "Base 100"
    fig.update_layout(
        xaxis_title="Date", yaxis_title=y_title, hovermode="x unified", margin={"t": 30}
    )

    returns = {t: calculate_period_return(rows) for t, rows in series.items()}
    kpis = []
    for t, rows in series.items():
        vol = annualized_volatility(rows)
        lines = [
            html.H4(LABELS[t]),
            html.P(f"Rendement : {returns[t]:+.2f} %"),
            html.P(
                f"Volatilité annualisée : {vol:.1f} %"
                if vol is not None
                else "Volatilité : n/d"
            ),
        ]
        if t != BENCHMARK:
            rel = calculate_relative_performance(returns[t], returns[BENCHMARK])
            lines.append(html.P(f"Vs S&P 500 : {rel:+.2f} pts"))
        kpis.append(html.Div(lines, className="kpi"))
    return fig, kpis, ""


def create_app(data: dict, source: str) -> Dash:
    """Crée l'application Dash à partir de données déjà chargées."""
    app = Dash(__name__, title="MarketPulse")
    if source == "live":
        banner = "Source : Yahoo Finance (données LIVE), cours de clôture ajustés, fréquence journalière."
    else:
        banner = (
            "Attention : données d'échantillon FICTIVES (hors ligne), pas des données LIVE. "
            "Yahoo Finance est indisponible ou le mode --sample est activé."
        )

    app.layout = html.Div(
        style={"fontFamily": "sans-serif", "maxWidth": "1100px", "margin": "auto"},
        children=[
            html.H1("MarketPulse : NVIDIA et Microsoft face au S&P 500"),
            html.P(banner, id="source-banner"),
            html.Div(
                style={"display": "flex", "gap": "40px"},
                children=[
                    html.Div(
                        [
                            html.Label("Période"),
                            dcc.RadioItems(
                                id="period",
                                options=list(PERIODS),
                                value="1A",
                                inline=True,
                            ),
                        ]
                    ),
                    html.Div(
                        [
                            html.Label("Indicateur"),
                            dcc.RadioItems(
                                id="metric",
                                options=[
                                    {"label": "Base 100", "value": "base100"},
                                    {"label": "Écart vs S&P 500", "value": "gap"},
                                ],
                                value="base100",
                                inline=True,
                            ),
                        ]
                    ),
                ],
            ),
            html.P(id="error-message", style={"color": "crimson"}),
            dcc.Graph(id="chart"),
            html.Div(id="kpis", style={"display": "flex", "gap": "40px"}),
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
