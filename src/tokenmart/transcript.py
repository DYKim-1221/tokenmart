"""Reads the session records that Claude Code keeps in ~/.claude/projects."""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Union

# Claude Code writes these into the user's turn itself.
NOT_TYPED = (
    "<command-",
    "<local-command-",
    "<system-reminder>",
    "<bash-",
    "<task-",
    "Caveat:",
    "[Request interrupted by user",
)


@dataclass
class Usage:
    input: int = 0
    write_5m: int = 0
    write_1h: int = 0
    read: int = 0
    output: int = 0


@dataclass
class Call:
    """One request to the model."""

    id: str
    at: datetime
    model: str
    usage: Usage


@dataclass
class Prompt:
    text: str


Event = Union[Call, Prompt]


@dataclass
class Session:
    id: str
    folder: str
    threads: list[list[Event]]  # the main agent first, then every subagent
    entrypoint: str = ""  # "cli" for a terminal, "sdk-cli" for claude -p

    @property
    def calls(self) -> list[Call]:
        return [event for thread in self.threads for event in thread if isinstance(event, Call)]


def projects_folder() -> Path:
    home = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return Path(home) / "projects"


def find_sessions(root: Path | None = None) -> list[Path]:
    """Every session, the most recent one first."""
    files = (root or projects_folder()).glob("*/*.jsonl")
    return sorted(files, key=lambda file: file.stat().st_mtime, reverse=True)


def read_session(path: Path) -> Session:
    """Reads a session together with the subagents that it started."""
    session = Session(id=path.stem, folder="", threads=[])
    for file in [path, *sorted(path.with_suffix("").glob("subagents/**/*.jsonl"))]:
        rows = list(read_rows(file))
        for row in rows:
            session.folder = session.folder or row.get("cwd", "")
            session.entrypoint = session.entrypoint or row.get("entrypoint", "")
        session.threads.append(read_thread(rows))
    return session


def read_rows(path: Path) -> Iterator[dict[str, Any]]:
    wanted = (b'"assistant"', b'"user"')
    with path.open("rb") as lines:
        for line in lines:
            if not any(word in line for word in wanted):
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue  # the last line may still be half written
            if isinstance(row, dict) and row.get("type"):
                yield row


def read_thread(rows: Iterable[dict[str, Any]]) -> list[Event]:
    calls: dict[str, Call] = {}
    return [event for row in rows for event in events_of(row, calls)]


def events_of(row: dict[str, Any], calls: dict[str, Call]) -> Iterator[Event]:
    kind = row["type"]
    if kind == "assistant":
        yield from call_events(row, calls)
    elif kind == "user" and not row.get("isMeta") and not row.get("isCompactSummary"):
        yield from user_events(row.get("message", {}).get("content"))


def call_events(row: dict[str, Any], calls: dict[str, Call]) -> Iterator[Event]:
    """An answer is written as one row per block. The rows share an id and repeat the usage."""
    message = row["message"]
    usage = message.get("usage")
    if not usage or message.get("model") == "<synthetic>":
        return
    call = calls.get(message["id"])
    if call is None:
        at = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        call = calls[message["id"]] = Call(message["id"], at, message["model"], Usage())
        yield call
    call.usage = read_usage(usage, call.usage)


def read_usage(usage: dict[str, Any], before: Usage) -> Usage:
    written = usage.get("cache_creation_input_tokens") or 0
    one_hour = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
    return Usage(
        input=usage.get("input_tokens") or 0,
        write_5m=written - one_hour,
        write_1h=one_hour,
        read=usage.get("cache_read_input_tokens") or 0,
        output=max(usage.get("output_tokens") or 0, before.output),
    )


def user_events(content: Any) -> Iterator[Event]:
    if isinstance(content, str):
        content = [{"type": "text", "text": content}]
    for block in content or []:
        if block.get("type") == "text" and not block["text"].lstrip().startswith(NOT_TYPED):
            yield Prompt(block["text"])
