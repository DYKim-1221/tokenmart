# Development log

Token Mart is stocked in small steps, one an evening, so that each can be read and tried on its own. The sample in the
pictures is always the same session. It costs $4.10, and day by day the receipt says more about where that went.
Newest first.

- [x] What a session cost
- [x] It prints by itself
- [ ] Korean
- [ ] What the tokens bought
- [ ] A stamp and a coupon
- [ ] Nine things you didn't need
- [ ] A picture to share
- [ ] A whole week on one receipt
- [ ] Tried on a Mac, on Windows and on long real sessions
- [ ] `uvx tokenmart`, from PyPI

## Day 2 · January 1, 2027

<img src="docs/log/day-02.webp" width="567" alt="Claude Code after /exit, with the receipt below">

**Added**

- Token Mart is a plugin for Claude Code now. Leave a session with `/exit`, and its receipt prints below.
- It stays quiet after `/clear` and in sessions that a script runs.
- If it can't read a log, it says so and where to report it.

**Needed next**

- A receipt in Korean

## Day 1 · December 31, 2026

<img src="docs/log/day-01.webp" width="443" alt="The first receipt: Opus 5.6, 48 requests, 4.10 dollars">

**Added**

- The receipt of your latest Claude Code session, with the total to the cent. It reads the log that Claude Code
  keeps anyway, so it uses no tokens and sends nothing anywhere.
- A test holds the total against the one that Claude Code itself wrote down for the same session.
- `--demo` prints a made-up session in which a lot goes wrong. It costs $4.10, and day by day the receipt will say
  more about why.

**Needed next**

- A receipt that prints by itself when a session ends
