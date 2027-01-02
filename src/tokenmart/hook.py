"""Prints the receipt when a Claude Code session ends. No request is made to the model."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from tokenmart.receipt import make_receipt
from tokenmart.terminal import draw
from tokenmart.transcript import read_session

ISSUES = "https://github.com/DYKim-1221/tokenmart/issues"


def main() -> int:
    try:
        return handle(json.load(sys.stdin))
    except Exception as error:  # any update of Claude Code may change the log
        print(f"Token Mart can't read this session: {error!r}\n{ISSUES}", file=sys.stderr)
        return 2


def handle(event: dict[str, Any]) -> int:
    log = Path(event["transcript_path"])  # written with the first prompt
    if event.get("reason") in ("clear", "resume") or not log.exists():
        return 0
    session = read_session(log)
    if session.entrypoint != "cli" or not session.calls:
        return 0
    return print_at_the_end(draw(make_receipt(session)))


def print_at_the_end(lines: list[str]) -> int:
    terminal = find_terminal()
    if not terminal:
        print("\n" + "\n".join(lines), file=sys.stderr)
        return 2  # the only way in which Claude Code passes on what a SessionEnd hook says
    with open(terminal, "w", encoding="utf-8") as screen:
        screen.write("\r\n".join(["", *lines, ""]))
    return 0


def find_terminal() -> str:
    """Hooks have no terminal of their own, but Claude Code, which started this one, has."""
    pid = os.getppid()
    for _ in range(4):
        command = ["ps", "-o", "ppid=", "-o", "tty=", "-p", str(pid)]
        try:
            parent, tty = subprocess.run(command, capture_output=True, text=True).stdout.split()
        except (OSError, ValueError):  # Windows has no ps
            return ""
        if tty.strip("?"):
            return f"/dev/{tty}"
        pid = int(parent)
    return ""
