from enum import Enum


class ErrorCode(str, Enum):
    INVALID_SYMBOL = "INVALID_SYMBOL"
    BYBIT_API_ERROR = "BYBIT_API_ERROR"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    CALCULATION_ERROR = "CALCULATION_ERROR"


class AppError(Exception):
    def __init__(self, code: ErrorCode, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)
