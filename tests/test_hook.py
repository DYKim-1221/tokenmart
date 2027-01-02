import io
import json
from pathlib import Path
from typing import Any

import pytest

from tokenmart import hook

RECORDED = Path(__file__).parent / "recorded"


def run_hook(monkeypatch: pytest.MonkeyPatch, session: Path, event: str, **extra: Any) -> int:
    data = {"hook_event_name": event, "transcript_path": str(session), **extra}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(data)))
    return hook.main()


def test_prints_to_the_terminal_that_claude_code_ran_in(
    session: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    terminal = tmp_path / "tty"
    monkeypatch.setattr(hook, "find_terminal", lambda: str(terminal))
    assert run_hook(monkeypatch, session, "SessionEnd", reason="prompt_input_exit") == 0
    assert "TOKEN MART" in terminal.read_text(encoding="utf-8")
    assert capsys.readouterr() == ("", "")


def test_falls_back_to_what_claude_code_passes_on(
    session: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(hook, "find_terminal", lambda: "")
    assert run_hook(monkeypatch, session, "SessionEnd", reason="other") == 2
    assert "TOKEN MART" in capsys.readouterr().err


def test_stays_quiet_while_claude_code_is_still_on_the_screen(
    session: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_hook(monkeypatch, session, "SessionEnd", reason="clear") == 0
    assert capsys.readouterr() == ("", "")


def test_stays_quiet_in_scripts(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    scripted = RECORDED / "session.jsonl"
    assert run_hook(monkeypatch, scripted, "SessionEnd", reason="other") == 0
    assert capsys.readouterr() == ("", "")


def test_stays_quiet_when_nothing_was_bought(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_hook(monkeypatch, tmp_path / "new.jsonl", "SessionEnd", reason="other") == 0
    assert capsys.readouterr() == ("", "")


def test_says_so_when_it_cannot_read_the_log(
    session: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    session.write_text('{"type":"assistant","message":{"usage":{"input_tokens":1}}}\n')
    assert run_hook(monkeypatch, session, "SessionEnd", reason="other") == 2
    assert capsys.readouterr().err.startswith("Token Mart can't read this session")
