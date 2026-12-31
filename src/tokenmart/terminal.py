"""Draws a receipt with letters."""

from __future__ import annotations

from tokenmart.receipt import Receipt, Row

WIDTH = 40
COUNT, PRICE = 7, 9
THIN, THICK = "-" * WIDTH, "=" * WIDTH


def draw(receipt: Receipt) -> list[str]:
    lines = [
        center("TOKEN MART"),
        center("Claude Code branch"),
        THIN,
        pair(receipt.time, receipt.number),
        pair("Customer", receipt.visit),
        *([pair("Basket", receipt.folder)] if receipt.folder else []),
        THICK,
        columns("ITEM", "QTY", "PRICE"),
        THIN,
        *(draw_row(row) for row in receipt.rows),
        THICK,
        pair("TOTAL", receipt.total),
        THIN,
        *(line for text in receipt.small_print for line in wrap(text, WIDTH)),
    ]
    return [line.rstrip() for line in lines]


def draw_row(row: Row) -> str:
    return columns(row.name, row.count, row.price)


def columns(name: str, count: str, price: str) -> str:
    numbers = pad(count, COUNT, right=True) + pad(price, PRICE, right=True)
    return pad(name, WIDTH - COUNT - PRICE) + numbers


def pair(left: str, right: str) -> str:
    return pad(left, WIDTH - width(right)) + right


def width(text: str) -> int:
    return len(text)


def pad(text: str, columns: int = WIDTH, right: bool = False) -> str:
    text = shorten(text, columns)
    space = " " * (columns - width(text))
    return space + text if right else text + space


def shorten(text: str, columns: int) -> str:
    if width(text) <= columns:
        return text
    while text and width(text) >= columns:
        text = text[:-1]
    return text + "…"


def center(text: str) -> str:
    return " " * ((WIDTH - width(text)) // 2) + text


def wrap(text: str, columns: int) -> list[str]:
    lines, line = [], ""
    for word in text.split(" "):
        longer = f"{line} {word}" if line else word
        if width(longer) > columns and line:
            lines.append(line)
            longer = word
        line = shorten(longer, columns)
    return [*lines, line]
