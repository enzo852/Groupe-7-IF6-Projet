from src.app.dashboard import (
    annualized_volatility,
    build_view,
    create_app,
    filter_period,
)
from src.data.fetcher import load_sample_csv


def test_filter_period_keeps_last_days():
    rows = [
        {"date": "2026-01-01", "close": 1.0},
        {"date": "2026-03-01", "close": 2.0},
        {"date": "2026-03-20", "close": 3.0},
    ]
    assert [r["date"] for r in filter_period(rows, 30)] == ["2026-03-01", "2026-03-20"]
    assert filter_period([], 30) == []


def test_volatility_needs_three_points():
    assert annualized_volatility([{"date": "2026-01-01", "close": 1.0}]) is None
    rows = [
        {"date": f"2026-01-0{i}", "close": c} for i, c in enumerate([100, 102, 101], 1)
    ]
    assert annualized_volatility(rows) > 0


def test_build_view_with_sample_data():
    fig, kpis, error = build_view(load_sample_csv(), "1A", "base100")
    assert error == ""
    assert len(fig.data) == 3
    assert all(trace.y[0] == 100.0 for trace in fig.data)
    assert len(kpis) == 3


def test_build_view_gap_metric():
    fig, _, error = build_view(load_sample_csv(), "1A", "gap")
    assert error == ""
    assert len(fig.data) == 2


def test_build_view_missing_series_shows_message():
    data = load_sample_csv()
    data["MSFT"] = []
    _, kpis, error = build_view(data, "1A", "base100")
    assert "MSFT" in error
    assert kpis == []


def test_create_app_offline():
    app = create_app(load_sample_csv(), "sample")
    assert "FICTIVES" in str(app.layout)
