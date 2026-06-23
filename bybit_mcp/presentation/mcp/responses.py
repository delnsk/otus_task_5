import json
import logging
from datetime import UTC, datetime
from typing import Any

from bybit_mcp.domain.exceptions import AppError

logger = logging.getLogger(__name__)


def utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def success_response(tool: str, symbol: str, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "success",
        "tool": tool,
        "symbol": symbol.upper(),
        "timestamp_utc": utc_now_iso(),
        "data": data,
    }


def error_response(tool: str, symbol: str, error: AppError) -> dict[str, Any]:
    return {
        "status": "error",
        "tool": tool,
        "symbol": symbol.upper() if symbol else "",
        "timestamp_utc": utc_now_iso(),
        "error": {
            "code": error.code.value,
            "message": error.message,
        },
    }


def to_json_text(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)
