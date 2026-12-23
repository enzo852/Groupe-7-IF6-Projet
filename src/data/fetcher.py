from __future__ import annotations

import csv
import math
from pathlib import Path

import pandas as pd
import yfinance as yf

DEFAULT_TICKERS = ("NVDA", "MSFT", "^GSPC")
SAMPLE_CSV_PATH = Path(__file__).parent / "sample_data.csv"


def _normalize_dataframe(df: pd.DataFrame) -> list[dict[str, float | str]]:
    """Convertit un DataFrame Yahoo Finance en liste triée de dict {date, close}."""
    if df is None or df.empty:
        return []

    if "Close" not in df.columns:
        raise ValueError("Colonne 'Close' absente des données téléchargées.")

    close_series = df["Close"]
    if isinstance(close_series, pd.DataFrame):
        close_series = close_series.iloc[:, 0]

    records: list[dict[str, float | str]] = []
    for idx, raw_close in close_series.items():
        if pd.isna(raw_close):
            continue
        value = float(raw_close)
        if not math.isfinite(value):
            continue
        date_str = pd.Timestamp(idx).strftime("%Y-%m-%d")
        records.append({"date": date_str, "close": value})

    records.sort(key=lambda row: row["date"])
    return records


def fetch_ticker_history(
    ticker: str, period: str = "1y", interval: str = "1d"
) -> list[dict[str, float | str]]:
    """Télécharge et normalise l'historique d'un ticker via Yahoo Finance."""
    df = yf.download(
        ticker,
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False,
    )
    return _normalize_dataframe(df)


def fetch_all_series(
    tickers: tuple[str, ...] = DEFAULT_TICKERS,
    period: str = "1y",
    interval: str = "1d",
) -> dict[str, list[dict[str, float | str]]]:
    """Récupère les séries normalisées pour l'ensemble des tickers."""
    return {
        ticker: fetch_ticker_history(ticker, period=period, interval=interval)
        for ticker in tickers
    }


def load_sample_csv(
    filepath: Path = SAMPLE_CSV_PATH,
) -> dict[str, list[dict[str, float | str]]]:
    """Charge un jeu de données d'échantillon hors ligne depuis un CSV.

    Format attendu : date,ticker,close
    """
    if not filepath.exists():
        raise FileNotFoundError(f"Fichier d'échantillon introuvable : {filepath}")

    data: dict[str, list[dict[str, float | str]]] = {}
    with filepath.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            ticker = row["ticker"].strip()
            raw_close = row["close"].strip()
            if not raw_close:
                continue
            value = float(raw_close)
            if not math.isfinite(value):
                continue
            data.setdefault(ticker, []).append(
                {"date": row["date"].strip(), "close": value}
            )

    for rows in data.values():
        rows.sort(key=lambda r: r["date"])
    return data
