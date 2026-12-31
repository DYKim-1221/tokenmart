import pytest

from tokenmart.basket import fill_basket
from tokenmart.demo import FOLDER, Story
from tokenmart.transcript import Session, read_thread


def session_of(story: Story) -> Session:
    return Session("story", FOLDER, [read_thread(story.rows)])


def test_counts_the_requests_to_a_model() -> None:
    story = Story()
    story.call("One.")
    story.call("Two.")
    basket = fill_basket(session_of(story))
    assert basket.models["Opus 5.6"].count == 2
    assert basket.models["Opus 5.6"].cost == pytest.approx(basket.total)


def test_unknown_models_are_named() -> None:
    story = Story()
    story.call("Hello.")
    story.rows[-1]["message"]["model"] = "claude-opus-9"
    basket = fill_basket(session_of(story))
    assert (basket.total, basket.unknown_models) == (0, {"claude-opus-9"})
