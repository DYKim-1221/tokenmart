from pathlib import Path

import pytest

from tokenmart import cli


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str) -> int:
    monkeypatch.setattr("sys.argv", ["tokenmart", *arguments])
    return cli.main()


def test_prints_the_newest_session(
    session: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(monkeypatch) == 0
    printed = capsys.readouterr().out
    assert "TOKEN MART" in printed and "$0.14" in printed


def test_offers_the_sample_when_there_is_no_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
    assert run(monkeypatch) == 1
    assert "tokenmart --demo" in capsys.readouterr().err
    assert run(monkeypatch, "--demo") == 0
    assert "$4.10" in capsys.readouterr().out
