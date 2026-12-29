"""Conditions of metadata filters, such as ``>500`` or ``>=2026-01 <2026-04``."""

import math
import operator
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any

_COMPARE: dict[str, Callable[[Any, Any], bool]] = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}
_OPERATOR = re.compile(r"(>=|<=|>|<)")
_DATE = re.compile(
    r"(\d{4})(?:-(\d\d?)(?:-(\d\d?)(?:[ T](\d\d?):(\d\d)(?::(\d\d))?.*)?)?)?"
)
# Generic file dates are stored in this form, e.g. "Thu Dec  3 09:29:44 2026".
_CTIME = "%a %b %d %H:%M:%S %Y"


def _number(text: str) -> float | None:
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _date(text: str) -> tuple[int, ...] | None:
    """Return year, month, day and time as far as given; time zones are ignored."""
    if match := _DATE.fullmatch(text):
        return tuple(int(part) for part in match.groups() if part is not None)
    try:
        return datetime.strptime(text, _CTIME).timetuple()[:6]
    except ValueError:
        return None


def is_comparable(text: str) -> bool:
    """Return whether a value is a number or a date."""
    return _number(text) is not None or _date(text) is not None


def _compare(stored: str, name: str, wanted: str) -> bool:
    compare = _COMPARE.get(name, operator.eq)
    number, limit = _number(stored), _number(wanted)
    if number is not None and limit is not None:
        return compare(number, limit)
    date, day = _date(stored), _date(wanted)
    if date is not None and day is not None:
        # Compare at the precision of the wanted date: "2026-04-15" is the whole day.
        return compare(date[: len(day)], day)
    return name == "=" and stored == wanted


def split_conditions(value: str) -> list[tuple[str, str]]:
    """Return the operators and values of a condition such as ``>=100 <=500``."""
    parts = (
        [part.strip() for part in _OPERATOR.split(value)[1:]]
        if value[:1] in ("<", ">")
        else []
    )
    return list(zip(parts[::2], parts[1::2]))


def parse_filter(text: str) -> tuple[str, str]:
    """Split ``Field:Value``, ``Field=Value`` or ``Field>Value``; raise ValueError if invalid."""
    match = re.fullmatch(r"\s*([^:=<>]+?)\s*(?:[:=]\s*=?|(?=[<>]))(.*)", text)
    if match is None:
        raise ValueError(
            "metadata expects Field:Value, e.g. metadata=Language:en or metadata=WordCount>500"
        )
    return match.group(1), check_value(match.group(2))


def check_value(text: str) -> str:
    """Return the value without quotes; raise ValueError if it is empty or not comparable."""
    value = text.strip().strip("'\"").strip()
    if not value:
        raise ValueError("metadata expects a value")
    if conditions := split_conditions(value):
        if not all(is_comparable(wanted) for _, wanted in conditions):
            raise ValueError(
                "<, >, <= and >= need a number or a date, e.g. >500 or >=2026-01-31"
            )
        value = " ".join(name + wanted for name, wanted in conditions)
    return value


def matches(stored: Any, value: str) -> bool:
    """Return whether a stored value meets every condition of a filter value."""
    conditions = split_conditions(value) or [("=", value)]
    return all(_compare(str(stored), name, wanted) for name, wanted in conditions)


def describe(field: str, value: str) -> str:
    """Return a filter as text, such as ``Language=en`` or ``WordCount >500``."""
    return f"{field} {value}" if value[:1] in ("<", ">") else f"{field}={value}"
