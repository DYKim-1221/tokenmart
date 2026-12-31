"""Anthropic's list prices on 2026-12-31, in US dollars per million tokens.

https://platform.claude.com/docs/en/about-claude/pricing
"""

from __future__ import annotations

import re
from typing import NamedTuple


class Price(NamedTuple):
    input: float
    output: float
    cache_read: float

    @property
    def write_5m(self) -> float:
        return self.input * 1.25

    @property
    def write_1h(self) -> float:
        return self.input * 2


PRICES = {
    "fable-5.2": Price(8, 40, 0.20),
    "fable-5.1": Price(10, 50, 0.25),
    "fable-5": Price(10, 50, 1),
    "opus-5.6": Price(4, 20, 0.20),
    "opus-5.5": Price(4, 20, 0.20),
    "opus-5": Price(5, 25, 0.50),
    "opus-4.8": Price(5, 25, 0.50),
    "opus-4.7": Price(5, 25, 0.50),
    "opus-4.6": Price(5, 25, 0.50),
    "opus-4.5": Price(5, 25, 0.50),
    "opus-4.1": Price(15, 75, 1.50),
    "opus-4": Price(15, 75, 1.50),
    "sonnet-5.6": Price(2, 10, 0.10),
    "sonnet-5.5": Price(2, 10, 0.10),
    "sonnet-5": Price(2, 10, 0.20),
    "sonnet-4.6": Price(3, 15, 0.30),
    "sonnet-4.5": Price(3, 15, 0.30),
    "sonnet-4": Price(3, 15, 0.30),
    "haiku-5.5": Price(0.10, 0.50, 0.01),
    "haiku-4.5": Price(1, 5, 0.10),
}

# Matches claude-opus-5-6, claude-haiku-4-5-20251001 and us.anthropic.claude-sonnet-4-20250514-v1:0.
MODEL_ID = re.compile(r"(fable|mythos|opus|sonnet|haiku)-(\d+)(?:[-.](\d{1,2}))?(?!\d)")


def model_key(model_id: str) -> str | None:
    match = MODEL_ID.search(model_id)
    if not match:
        return None
    family, major, minor = match.groups()
    return f"{family}-{major}.{minor}" if minor and minor != "0" else f"{family}-{major}"


def model_name(model_id: str) -> str:
    key = model_key(model_id)
    return key.replace("-", " ").capitalize() if key else model_id


def price_of(model_id: str) -> Price | None:
    """The price of a model, or None if it isn't in the table."""
    key = model_key(model_id)
    return PRICES.get(key.replace("mythos", "fable")) if key else None
