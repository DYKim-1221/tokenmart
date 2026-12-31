"""Turns a session into the lines of a receipt."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import PurePath

from tokenmart.basket import fill_basket
from tokenmart.transcript import Prompt, Session


@dataclass(frozen=True)
class Row:
    name: str
    count: str
    price: str


@dataclass(frozen=True)
class Receipt:
    number: str
    time: str
    folder: str
    visit: str
    rows: list[Row]
    total: str
    small_print: list[str]


def make_receipt(session: Session) -> Receipt:
    basket = fill_basket(session)
    times = [call.at for call in session.calls]
    prompts = sum(isinstance(event, Prompt) for event in session.threads[0])
    cents = share_cents([line.cost for line in basket.models.values()])
    small_print = ["API list prices. On a subscription this isn't what you paid."]
    if basket.unknown_models:
        small_print.append(f"No price known for {', '.join(sorted(basket.unknown_models))}")
    return Receipt(
        number=f"No.{session.id[:6].upper()}",
        time=f"{max(times).astimezone():%Y-%m-%d (%a) %H:%M}",
        folder=PurePath(session.folder).name,
        visit=f"{prompts} prompt{'' if prompts == 1 else 's'}, {format_length(length_of(session))}",
        rows=[
            Row(name, f"{line.count:,}", dollars(amount))
            for (name, line), amount in zip(basket.models.items(), cents)
        ],
        total=dollars(sum(cents)),
        small_print=small_print,
    )


def share_cents(costs: list[float]) -> list[int]:
    """Rounds to whole cents so that the lines still add up to the total."""
    exact = [cost * 100 for cost in costs]
    cents = [math.floor(value) for value in exact]
    missing = round(sum(exact)) - sum(cents)
    by_remainder = sorted(range(len(costs)), key=lambda i: cents[i] - exact[i])
    for i in by_remainder[:missing]:
        cents[i] += 1
    return cents


def dollars(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def length_of(session: Session) -> float:
    """Minutes from the first request to the last one."""
    times = [call.at for call in session.calls]
    return (max(times) - min(times)).total_seconds() / 60


def format_length(minutes: float) -> str:
    if minutes < 1:
        return "under a minute"
    hours, rest = divmod(round(minutes), 60)
    return f"{hours}h {rest}m" if hours else f"{rest}m"
