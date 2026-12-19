import pytest

from src.analytics.metrics import (
    align_three_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)


def test_align_three_series_keeps_only_common_dates():
    nvda = [{"date": "2026-01-02", "close": 110}, {"date": "2026-01-01", "close": 100}]
    msft = [{"date": "2026-01-02", "close": 400}, {"date": "2026-01-03", "close": 404}]
    sp500 = [
        {"date": "2026-01-01", "close": 5000},
        {"date": "2026-01-02", "close": 5050},
    ]

    a, b, bench = align_three_series(nvda, msft, sp500)
    assert len(a) == len(b) == len(bench) == 1
    assert a[0]["date"] == "2026-01-02"


def test_align_three_series_empty_intersection():
    nvda = [{"date": "2026-01-01", "close": 100}]
    msft = [{"date": "2026-01-02", "close": 400}]
    sp500 = [{"date": "2026-01-03", "close": 5000}]

    assert align_three_series(nvda, msft, sp500) == ([], [], [])


def test_period_return_and_relative_performance():
    nvda = [{"date": "2026-01-01", "close": 100}, {"date": "2026-01-02", "close": 120}]
    sp500 = [
        {"date": "2026-01-01", "close": 5000},
        {"date": "2026-01-02", "close": 5500},
    ]

    r_nvda = calculate_period_return(nvda)
    r_sp500 = calculate_period_return(sp500)

    assert r_nvda == pytest.approx(20.0)
    assert r_sp500 == pytest.approx(10.0)
    assert calculate_relative_performance(r_nvda, r_sp500) == pytest.approx(10.0)


def test_base_100_starts_at_100():
    msft = [{"date": "2026-01-01", "close": 400}, {"date": "2026-01-02", "close": 440}]
    base = calculate_base_100(msft)
    assert base[0]["value"] == pytest.approx(100.0)
    assert base[-1]["value"] == pytest.approx(110.0)


def test_empty_series_raises_value_error():
    with pytest.raises(ValueError):
        calculate_period_return([])
    with pytest.raises(ValueError):
        calculate_base_100([])


def test_zero_first_close_raises_zero_division_error():
    zero_series = [
        {"date": "2026-01-01", "close": 0},
        {"date": "2026-01-02", "close": 10},
    ]
    with pytest.raises(ZeroDivisionError):
        calculate_period_return(zero_series)
    with pytest.raises(ZeroDivisionError):
        calculate_base_100(zero_series)


@pytest.mark.parametrize("bad_value", [None, float("nan"), float("inf")])
def test_invalid_close_values_raise_value_error(bad_value):
    bad_series = [
        {"date": "2026-01-01", "close": bad_value},
        {"date": "2026-01-02", "close": 10},
    ]
    with pytest.raises(ValueError):
        calculate_period_return(bad_series)
    with pytest.raises(ValueError):
        calculate_base_100(bad_series)
