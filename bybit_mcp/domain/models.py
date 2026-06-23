from dataclasses import asdict, dataclass
from typing import Any, Literal


@dataclass(frozen=True)
class Candle:
    timestamp_ms: int
    open: float
    high: float
    low: float
    close: float
    volume: float
    turnover: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Pivot:
    type: Literal["peak", "trough"]
    price: float
    timestamp_ms: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
