"""A made-up session for --demo, written down the way Claude Code does it."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from typing import Any

from tokenmart.transcript import Session, read_thread

MODEL = "claude-opus-5-6"
FOLDER = "/home/you/bookshop"
INSTRUCTIONS = 31_000  # tokens that every session starts with

WORDS = {
    "ask": "Some orders are charged twice. Find out why and fix it.",
    "log": "The log is in logs/server.log.",
    "wrong": "No, the retry has to stay. Only the second charge is wrong.",
    "more": "Now show the receipt number on the order page.",
    "sorry": "I apologize for the confusion.",
    "right": "You're absolutely right!",
    "plan": "I'll look at the checkout first.",
    "done": "Fixed. An order is now charged once, even when the request is retried.",
}


class Story:
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []
        self.at = datetime(2026, 12, 30, 5, 12, tzinfo=timezone.utc)
        self.context = INSTRUCTIONS
        self.sent = 0  # size of the last request
        self.steps = 0

    def ask(self, text: str) -> None:
        self.rows.append({"type": "user", "message": {"content": text}})
        self.context += tokens_in(text)

    def call(
        self,
        text: str = "",
        tools: Sequence[dict[str, Any]] = (),
        thinking: int = 0,
        pause: float = 0.4,
    ) -> None:
        """One request, and an answer that says something, uses tools or both."""
        self.at += timedelta(minutes=pause)
        self.steps += 1
        written = tokens_in(text) + sum(tokens_in(str(tool["input"])) + 25 for tool in tools)
        read = self.sent if pause < 60 else 0
        usage = {
            "input_tokens": 3,
            "cache_creation_input_tokens": self.context - read,
            "cache_creation": {"ephemeral_1h_input_tokens": self.context - read},
            "cache_read_input_tokens": read,
            "output_tokens": written + thinking,
            "output_tokens_details": {"thinking_tokens": thinking},
        }
        content = [*([{"type": "text", "text": text}] if text else []), *tools]
        message = {"id": f"msg_{self.steps}", "model": MODEL, "content": content, "usage": usage}
        self.rows.append(
            {"type": "assistant", "timestamp": self.at.isoformat(), "message": message}
        )
        self.sent = self.context
        self.context += written

    def use(
        self,
        name: str,
        size: int,
        *,
        result: str = "",
        error: bool = False,
        text: str = "",
        thinking: int = 0,
        pause: float = 0.4,
        **arguments: str,
    ) -> None:
        """One request with one tool call, and a result of about `size` tokens."""
        id = f"tool_{self.steps}"
        self.call(
            text,
            [{"type": "tool_use", "id": id, "name": name, "input": arguments}],
            thinking,
            pause,
        )
        topic = arguments.get("file_path") or arguments.get("command") or name
        result = result or filler(topic, size)
        block = {"type": "tool_result", "tool_use_id": id, "content": result, "is_error": error}
        self.rows.append({"type": "user", "message": {"content": [block]}})
        self.context += tokens_in(result)


def tokens_in(text: str) -> int:
    return round(len(text) * 0.3)


def filler(topic: str, size: int) -> str:
    lines = [f"{topic}, line {number}: the contents of this line" for number in range(1, 2 + size)]
    text = "\n".join(lines)
    return text[: round(size / 0.3)]


def demo_session() -> Session:
    words = WORDS
    missed = "<tool_use_error>String to replace not found in file.</tool_use_error>"
    checkout, payment, orders = (
        f"{FOLDER}/{name}.py" for name in ("checkout", "payment", "orders")
    )
    tests = "pytest -q tests/test_checkout.py"
    failed = filler("FAILED test_checkout", 900)
    retry, once = "    charge(order)\n" * 9, "    if not order.paid:\n        charge(order)\n" * 9

    s = Story()
    s.ask(words["ask"])
    s.use("Read", 5100, file_path=checkout, text=words["plan"], thinking=2300)
    s.use("Read", 4000, file_path=payment)
    s.use("Grep", 700, pattern="charge\\(")
    s.use("Read", 5100, file_path=checkout)
    s.ask(words["log"])
    s.use("Bash", 17_500, command="cat logs/server.log", thinking=2300)
    s.use("Read", 3100, file_path=orders)
    s.use("Bash", 0, command=tests, result=failed)
    s.use("Bash", 0, command=tests, result=failed)
    s.use("Edit", 60, file_path=checkout, old_string=retry, new_string=once, thinking=6200)
    s.use("Bash", 0, command=tests, result=failed + "!")
    s.use("Read", 4000, file_path=payment)
    s.use(
        "Edit", 0, file_path=payment, old_string="pay", new_string=once, result=missed, error=True
    )
    s.use("Read", 4000, file_path=payment, text=words["sorry"])
    s.use("Edit", 60, file_path=payment, old_string="paid", new_string=retry, thinking=4700)
    s.ask(words["wrong"])
    s.use("Edit", 60, file_path=checkout, old_string=once, new_string=retry, text=words["right"])
    s.use("Bash", 0, command="pyhton -m pytest", result="pyhton: command not found", error=True)
    s.use("Read", 5100, file_path=checkout)
    s.use("Edit", 60, file_path=checkout, old_string="retry", new_string=once, thinking=8100)
    for _ in range(3):
        s.use("Bash", 260, command=tests)
    s.use("Read", 5100, file_path=checkout, text=words["sorry"])
    s.use("Write", 60, file_path=f"{FOLDER}/tests/test_retry.py", content=filler("def test", 2600))
    s.use("Bash", 7400, command="docker compose logs web", thinking=3100)
    s.ask(words["more"])
    s.use("Read", 2600, file_path=f"{FOLDER}/templates/order.html", pause=95)
    s.use(
        "Edit", 0, file_path=orders, old_string="number", new_string="no", result=missed, error=True
    )
    s.use("Read", 3100, file_path=orders, text=words["sorry"])
    for part in ("model", "view", "page", "style", "email", "export"):
        code = filler(part, 1800)
        s.use("Read", 2300, file_path=f"{FOLDER}/{part}.py", thinking=3600)
        s.use("Edit", 60, file_path=f"{FOLDER}/{part}.py", old_string=part, new_string=code)
        s.use("Bash", 420, command=f"pytest -q tests/test_{part}.py")
    s.use("Read", 4000, file_path=payment)
    s.use("Bash", 300, command="git diff --stat", text=words["right"], thinking=4400)
    s.call(words["done"] * 3)
    return Session("sample", FOLDER, [read_thread(s.rows)])
