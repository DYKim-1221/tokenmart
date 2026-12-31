from tokenmart.demo import demo_session
from tokenmart.receipt import make_receipt, share_cents
from tokenmart.terminal import WIDTH, draw, width


def cents(price: str) -> int:
    return round(float(price.replace("$", "").replace(",", "")) * 100)


def test_printed_prices_add_up_to_the_cent() -> None:
    receipt = make_receipt(demo_session())
    assert sum(cents(row.price) for row in receipt.rows) == cents(receipt.total) == 410


def test_odd_cents_go_to_the_largest_remainders() -> None:
    assert share_cents([0.014, 0.014, 0.002]) == [2, 1, 0]
    assert share_cents([0.016, 0.004]) == [2, 0]


def test_no_line_is_wider_than_the_paper() -> None:
    assert max(map(width, draw(make_receipt(demo_session())))) == WIDTH
