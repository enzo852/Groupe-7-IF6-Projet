import pandas as pd
import pytest

from src.analytics.metrics import align_three_series
from src.data.fetcher import _normalize_dataframe, load_sample_csv


def test_normalize_dataframe_filters_nan_and_sorts():
    idx = pd.to_datetime(["2026-01-05", "2026-01-02", "2026-01-06"])
    df = pd.DataFrame({"Close": [122.0, 120.5, float("nan")]}, index=idx)

    result = _normalize_dataframe(df)
    assert result == [
        {"date": "2026-01-02", "close": 120.5},
        {"date": "2026-01-05", "close": 122.0},
    ]


def test_normalize_dataframe_empty():
    assert _normalize_dataframe(pd.DataFrame()) == []


def test_normalize_dataframe_missing_close_column():
    df = pd.DataFrame({"Open": [100.0]}, index=pd.to_datetime(["2026-01-02"]))
    with pytest.raises(ValueError):
        _normalize_dataframe(df)


def test_load_sample_csv_integrates_with_analytics():
    data = load_sample_csv()
    assert {"NVDA", "MSFT", "^GSPC"}.issubset(data.keys())

    a, b, bench = align_three_series(data["NVDA"], data["MSFT"], data["^GSPC"])
    assert len(a) == len(b) == len(bench) > 0
