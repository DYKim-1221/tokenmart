"""Adds up what a session cost."""

from __future__ import annotations

from dataclasses import dataclass, field

from tokenmart.prices import Price, model_name, price_of
from tokenmart.transcript import Session, Usage


@dataclass
class Line:
    """One line of the receipt."""

    count: int = 0
    cost: float = 0

    def add(self, count: int, cost: float) -> None:
        self.count += count
        self.cost += cost


@dataclass
class Basket:
    total: float = 0
    models: dict[str, Line] = field(default_factory=dict)
    unknown_models: set[str] = field(default_factory=set)


def fill_basket(session: Session) -> Basket:
    basket = Basket()
    for call in session.calls:
        price = price_of(call.model)
        if not price:
            basket.unknown_models.add(call.model)
            continue
        cost = cost_of(call.usage, price)
        basket.total += cost
        basket.models.setdefault(model_name(call.model), Line()).add(1, cost)
    return basket


def cost_of(usage: Usage, price: Price) -> float:
    return (
        usage.input * price.input
        + usage.write_5m * price.write_5m
        + usage.write_1h * price.write_1h
        + usage.read * price.cache_read
        + usage.output * price.output
    ) / 1e6
