import shutil
from pathlib import Path

import pytest

RECORDED = Path(__file__).parent / "recorded"


@pytest.fixture
def session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A recorded session, in a home of its own."""
    folder = tmp_path / "projects" / "shop"
    shutil.copytree(RECORDED, folder)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
    return folder / "session.jsonl"
