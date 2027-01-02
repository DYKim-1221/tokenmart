import shutil
from pathlib import Path

import pytest

RECORDED = Path(__file__).parent / "recorded"


@pytest.fixture
def session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A session recorded in a terminal, in a home of its own."""
    folder = tmp_path / "projects" / "shop"
    shutil.copytree(RECORDED, folder)
    file = folder / "session.jsonl"
    file.write_text(
        file.read_text(encoding="utf-8").replace('"sdk-cli"', '"cli"'), encoding="utf-8"
    )
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
    return file
