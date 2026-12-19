import math


def _parse_valid_close(row):
    """Convertir le champ 'close' en float fini, sinon lever ValueError."""
    raw = row.get("close")
    if raw is None:
        raise ValueError("La valeur 'close' est absente (None).")
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Valeur 'close' invalide : {raw!r}") from exc
    if not math.isfinite(value):
        raise ValueError(f"La valeur 'close' doit être finie (pas NaN/inf) : {value}")
    return value


def align_three_series(series_a, series_b, benchmark):
    """Aligner 3 séries sur leurs dates communes, triées chronologiquement.

    Retourne trois listes vides ([], [], []) s'il n'y a aucune date commune.
    """
    dates_a = {row["date"]: row for row in series_a}
    dates_b = {row["date"]: row for row in series_b}
    dates_bench = {row["date"]: row for row in benchmark}

    common_dates = sorted(
        set(dates_a.keys()) & set(dates_b.keys()) & set(dates_bench.keys())
    )
    if not common_dates:
        return [], [], []

    aligned_a = [dates_a[d] for d in common_dates]
    aligned_b = [dates_b[d] for d in common_dates]
    aligned_bench = [dates_bench[d] for d in common_dates]

    return aligned_a, aligned_b, aligned_bench


def calculate_period_return(prices):
    """Calculer le rendement total en pourcentage sur la période."""
    if not prices:
        raise ValueError("La série de prix est vide.")
    first = _parse_valid_close(prices[0])
    last = _parse_valid_close(prices[-1])
    if first == 0:
        raise ZeroDivisionError("Le premier prix ne peut pas être 0.")
    return ((last - first) / first) * 100.0


def calculate_relative_performance(asset_return, benchmark_return):
    """Performance relative en points de pourcentage."""
    return asset_return - benchmark_return


def calculate_base_100(prices):
    """Normaliser une série en base 100 (démarre à 100.0)."""
    if not prices:
        raise ValueError("La série de prix est vide.")
    first = _parse_valid_close(prices[0])
    if first == 0:
        raise ZeroDivisionError("Le premier prix ne peut pas être 0.")
    return [
        {
            "date": row["date"],
            "value": (_parse_valid_close(row) / first) * 100.0,
        }
        for row in prices
    ]
