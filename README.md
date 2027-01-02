# Token Mart

A receipt for Claude Code. When you leave a session, it prints what the session cost, to the cent.

<img src="docs/receipt.webp" width="440" alt="The receipt of a sample session in a terminal. The total is 4.10 dollars">

The receipt prints when you leave a session.
It reads the log that Claude Code already keeps on your computer, so it uses no tokens and sends nothing anywhere.

Next come the groceries: what the tokens bought, and what you didn't need.
The mart is stocked in the evening, one small thing at a time. The [log](DEVLOG.md) says what came in.

## Get one

In Claude Code:

```
/plugin marketplace add DYKim-1221/tokenmart
/plugin install tokenmart@tokenmart
```

From then on, `/exit` prints the receipt of the session you leave.

New items reach you by themselves if you turn on auto-update: run `/plugin`, open **Marketplaces** and choose tokenmart.

Or in a terminal, without installing it, if you have [uv](https://docs.astral.sh/uv/):

```sh
uvx --from git+https://github.com/DYKim-1221/tokenmart tokenmart
```

Add `--demo` for the sample on this page.

## Does it add up?

Yes, to the cent. Claude Code logs the exact number of tokens of every request, and the receipt multiplies them by [Anthropic's list prices](https://platform.claude.com/docs/en/about-claude/pricing). A test compares the total with the one that Claude Code itself wrote down for the same session. The background requests that name or summarize a session aren't in the log, so they aren't on the receipt either.

On a Pro or Max plan you don't pay per token. Read the prices as a measure of how much of your limit went where.

## Good to know

- Sessions run by scripts (`claude -p`) don't print one.
- It needs Python 3.9 or newer, as `python3`, and nothing else.
- Fast mode, US-only processing and long prompts to Haiku 5.5 cost extra. The receipt doesn't know that yet.
- Tried with Claude Code 2.1.358 on Linux. The log format isn't documented, so an update may break things. Please open an issue with the version if it does.
- For totals by day and model, use [ccusage](https://github.com/ryoppippi/ccusage). To print on real thermal paper, see [claude-receipts](https://github.com/chrishutchinson/claude-receipts).

## Development

```sh
uv sync
uv run pytest && uv run mypy && uv run ruff check
```

[`transcript.py`](src/tokenmart/transcript.py) reads the log, [`basket.py`](src/tokenmart/basket.py) works out what it cost, and [`terminal.py`](src/tokenmart/terminal.py) prints it.

MIT License
