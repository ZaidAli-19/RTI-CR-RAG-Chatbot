"""Shared validation and parsing helpers for domain data models."""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any, Optional


def require_non_empty_str(value: Any, field_name: str) -> str:
    """Validate that a field is a non-empty string and return it stripped."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field_name}' must be a non-empty string.")
    return value.strip()


def validate_optional_str(value: Any, field_name: str) -> Optional[str]:
    """Validate an optional string, normalizing blank strings to None."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"'{field_name}' must be a string or None.")
    stripped = value.strip()
    return stripped or None


def validate_int(
    value: Any,
    field_name: str,
    *,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None,
) -> int:
    """Validate an integer (rejecting booleans) with optional bounds."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"'{field_name}' must be an integer.")
    if min_value is not None and value < min_value:
        raise ValueError(f"'{field_name}' must be >= {min_value}.")
    if max_value is not None and value > max_value:
        raise ValueError(f"'{field_name}' must be <= {max_value}.")
    return value


def validate_optional_int(
    value: Any,
    field_name: str,
    *,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None,
) -> Optional[int]:
    """Validate an optional integer with optional bounds."""
    if value is None:
        return None
    return validate_int(
        value, field_name, min_value=min_value, max_value=max_value
    )


def parse_datetime(
    value: Any, field_name: str, *, required: bool = True
) -> Optional[datetime]:
    """Accept a datetime object or ISO-8601 string and return a datetime."""
    if value is None:
        if required:
            raise ValueError(f"'{field_name}' is required and must be a datetime.")
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return datetime.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(
                f"'{field_name}' must be a valid datetime or ISO-8601 string."
            ) from exc
    raise ValueError(f"'{field_name}' must be a datetime object or ISO-8601 string.")


def validate_embedding(value: Any) -> Optional[list[float]]:
    """Validate an optional embedding vector as a non-empty list of finite floats."""
    if value is None:
        return None
    if not isinstance(value, list) or len(value) == 0:
        raise ValueError("'embedding' must be a non-empty list of floats or None.")
    normalized: list[float] = []
    for idx, item in enumerate(value):
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValueError(f"'embedding[{idx}]' must be a numeric float value.")
        num = float(item)
        if not math.isfinite(num):
            raise ValueError(f"'embedding[{idx}]' must be a finite number.")
        normalized.append(num)
    return normalized
