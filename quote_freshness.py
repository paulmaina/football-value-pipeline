"""Shared live-quote timing rules; callers supply the evaluation clock."""
from functools import lru_cache
import re

import pandas as pd

MAX_QUOTE_AGE_HOURS = 24.0
MAX_FUTURE_SKEW_MINUTES = 5.0


# Text that starts with a full date always reads as the same moment; "10:30" or "now" depends on the day it is read.
_DATED = re.compile(r'\d{4}-\d{2}-\d{2}')


def quote_utc(value):
    if type(value) is str and _DATED.match(value):
        return _dated_utc(value)
    return _read_utc(value)


@lru_cache(maxsize=65536)
def _dated_utc(text):
    """Each stamp read once: the weekly review replays every archived run, and reading the same stamps again and again
    was 30% of it (15 Dec 2026)."""
    return _read_utc(text)


def _read_utc(value):
    if value is None:
        return None
    try:
        stamp = pd.to_datetime(value, utc=True, errors='coerce')
    except (TypeError, ValueError, OverflowError):
        return None
    return stamp if isinstance(stamp, pd.Timestamp) and not pd.isna(stamp) else None


def quote_clock(value):
    clock = quote_utc(value)
    if clock is None:
        raise ValueError('Invalid quote evaluation time')
    return clock


def quote_is_fresh(value, as_of):
    updated, clock = quote_utc(value), quote_utc(as_of)
    if updated is None or clock is None:
        return False
    age_seconds = (clock-updated).total_seconds()
    return -MAX_FUTURE_SKEW_MINUTES*60 <= age_seconds <= MAX_QUOTE_AGE_HOURS*3600
