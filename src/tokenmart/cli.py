"""The tokenmart command."""

from __future__ import annotations

import argparse
import io
import sys

from tokenmart import __version__
from tokenmart.demo import demo_session
from tokenmart.receipt import make_receipt
from tokenmart.terminal import draw
from tokenmart.transcript import Session, find_sessions, projects_folder, read_session


def main() -> int:
    options = parse_options()
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")  # not the default on Windows
    session = demo_session() if options.demo else newest_session()
    if not session:
        print(f"No Claude Code session found in {projects_folder()}.", file=sys.stderr)
        print("See a sample with: tokenmart --demo", file=sys.stderr)
        return 1

    print("\n".join(draw(make_receipt(session))))
    return 0


def parse_options() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="tokenmart", description="Prints a receipt for a Claude Code session."
    )
    parser.add_argument("--demo", action="store_true", help="print a sample")
    parser.add_argument("--version", action="version", version=__version__)
    return parser.parse_args()


def newest_session() -> Session | None:
    for file in find_sessions():
        session = read_session(file)
        if session.calls:
            return session
    return None
