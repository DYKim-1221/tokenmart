import pytest

from tokenmart.prices import Price, model_name, price_of


@pytest.mark.parametrize(
    ("model", "name", "price"),
    [
        ("claude-opus-5-6", "Opus 5.6", Price(4, 20, 0.20)),
        ("claude-opus-5", "Opus 5", Price(5, 25, 0.50)),
        ("claude-haiku-4-5-20251001", "Haiku 4.5", Price(1, 5, 0.10)),
        ("claude-sonnet-4-20250514", "Sonnet 4", Price(3, 15, 0.30)),
        ("us.anthropic.claude-sonnet-4-5-20250929-v1:0", "Sonnet 4.5", Price(3, 15, 0.30)),
        ("claude-mythos-5-2", "Mythos 5.2", Price(8, 40, 0.20)),
    ],
)
def test_knows_a_model_by_any_of_its_ids(model: str, name: str, price: Price) -> None:
    assert model_name(model) == name
    assert price_of(model) == price


def test_cache_writes_cost_more_than_plain_input() -> None:
    price = price_of("claude-opus-5-6")
    assert price
    assert (price.write_5m, price.write_1h) == (5, 8)


@pytest.mark.parametrize("model", ["gpt-5", "claude-opus-9", ""])
def test_admits_that_it_does_not_know_a_price(model: str) -> None:
    assert price_of(model) is None
