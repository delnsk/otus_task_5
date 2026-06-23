from bybit_mcp.domain.models import Candle, Pivot


def _local_extrema(candles: list[Candle], depth: int) -> list[tuple[int, str, float]]:
    extrema: list[tuple[int, str, float]] = []
    for i in range(depth, len(candles) - depth):
        window = candles[i - depth : i + depth + 1]
        high = candles[i].high
        low = candles[i].low
        is_peak = high > max(candles[j].high for j in range(i - depth, i + depth + 1) if j != i)
        is_trough = low < min(candles[j].low for j in range(i - depth, i + depth + 1) if j != i)
        if is_peak:
            extrema.append((i, "peak", high))
        elif is_trough:
            extrema.append((i, "trough", low))
    return extrema


def _filter_by_deviation(
    extrema: list[tuple[int, str, float]],
    deviation_pct: float,
) -> list[tuple[int, str, float]]:
    if not extrema:
        return []

    deviation = deviation_pct / 100.0
    filtered: list[tuple[int, str, float]] = [extrema[0]]

    for idx, kind, price in extrema[1:]:
        last_idx, last_kind, last_price = filtered[-1]
        if kind == last_kind:
            if kind == "peak" and price >= last_price:
                filtered[-1] = (idx, kind, price)
            elif kind == "trough" and price <= last_price:
                filtered[-1] = (idx, kind, price)
            continue

        change = abs(price - last_price) / last_price
        if change >= deviation:
            filtered.append((idx, kind, price))

    return filtered


def build_zigzag(
    candles: list[Candle],
    depth: int = 12,
    deviation_pct: float = 0.5,
) -> list[Pivot]:
    if len(candles) < depth * 2 + 1:
        return []

    extrema = _local_extrema(candles, depth)
    if not extrema:
        return []

    filtered = _filter_by_deviation(extrema, deviation_pct)
    pivots: list[Pivot] = []
    for idx, kind, price in filtered:
        pivots.append(
            Pivot(
                type=kind,  # type: ignore[arg-type]
                price=price,
                timestamp_ms=candles[idx].timestamp_ms,
            )
        )
    return pivots
