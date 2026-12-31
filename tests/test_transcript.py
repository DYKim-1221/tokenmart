import json
import os
from pathlib import Path
from typing import Any

import pytest

from tokenmart.basket import fill_basket
from tokenmart.transcript import Call, Prompt, find_sessions, read_session

RECORDED = Path(__file__).parent / "recorded" / "session.jsonl"


def row(kind: str, content: Any, **extra: Any) -> dict[str, Any]:
    return {"type": kind, "message": {"role": kind, "content": content}, **extra}


def answer(id: str, *blocks: dict[str, Any], output: int = 10, **extra: Any) -> dict[str, Any]:
    usage = {"input_tokens": 1, "cache_read_input_tokens": 100, "output_tokens": output}
    message = {"id": id, "model": "claude-opus-5-6", "content": list(blocks), "usage": usage}
    return {
        "type": "assistant",
        "timestamp": "2026-12-31T00:00:00.000Z",
        "message": message,
        **extra,
    }


def save(path: Path, *rows: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return path


def test_total_is_the_one_that_claude_code_worked_out() -> None:
    """Recorded with Claude Code 2.1.358, which writes its own total into the same file."""
    rows = [json.loads(line) for line in RECORDED.read_text(encoding="utf-8").splitlines()]
    reported = next(row["totalCostUSD"] for row in rows if row["type"] == "cost-state")
    session = read_session(RECORDED)
    assert len(session.threads) == 2  # the helper that it started has a file of its own
    assert fill_basket(session).total == pytest.approx(reported)


def test_blocks_of_one_answer_count_once(tmp_path: Path) -> None:
    text = {"type": "text", "text": "Let me look."}
    tool = {"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "a.py"}}
    file = save(tmp_path / "s.jsonl", answer("m1", text, output=3), answer("m1", tool, output=40))
    [call] = read_session(file).calls
    assert call.usage.output == 40


def test_tells_prompts_from_what_claude_code_adds(tmp_path: Path) -> None:
    file = save(
        tmp_path / "s.jsonl",
        row("user", "Fix the bug"),
        row("user", "<command-name>/model</command-name>"),
        row("user", "Caveat: the messages below", isMeta=True),
        row("user", [{"type": "text", "text": "And add a test"}]),
        answer("m1"),
        row("user", [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]),
        row("user", [{"type": "text", "text": "[Request interrupted by user]"}]),
    )
    [events] = read_session(file).threads
    assert [type(event) for event in events] == [Prompt, Prompt, Call]


def test_reads_past_a_line_that_is_still_being_written(tmp_path: Path) -> None:
    file = save(tmp_path / "s.jsonl", answer("m1"))
    file.write_text(file.read_text() + '{"type":"assistant","mess', encoding="utf-8")
    assert len(read_session(file).calls) == 1


def test_ignores_errors_that_were_never_sent(tmp_path: Path) -> None:
    error = answer("m1")
    error["message"]["model"] = "<synthetic>"
    assert read_session(save(tmp_path / "s.jsonl", error)).calls == []


def test_finds_the_newest_session_first(tmp_path: Path) -> None:
    old = save(tmp_path / "project" / "old.jsonl", answer("m1"))
    new = save(tmp_path / "project" / "new.jsonl", answer("m2"))
    os.utime(old, (1, 1))
    assert find_sessions(tmp_path) == [new, old]
