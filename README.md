# AskFlow

A Discord FAQ bot that uses hybrid semantic matching to answer common questions automatically — no manual keyword lists, no rigid triggers.

## What it does

Server members ask questions in natural language, and AskFlow finds the closest matching FAQ using sentence embeddings, then confirms the match with an LLM before responding. Admins manage the FAQ set directly through slash commands.

## How it works

1. **Embedding search** — incoming messages are compared against stored FAQ questions using `sentence-transformers`, returning the closest semantic match.
2. **LLM confirmation** — the candidate match is confirmed via Groq (`openai/gpt-oss-120b`) before replying, filtering out false positives from embedding similarity alone.
3. **Threshold gating** — matches below `CONFIDENCE_THRESHOLD` (configurable via `.env`, defaults to `0.75` in code) are treated as no-match.

## Commands

| Command | Description | Permissions |
|---|---|---|
| `/faq_add` | Add a new FAQ entry | Manage Server |
| `/faq_edit` | Edit an FAQ entry by number (see `/faq_list`) | Manage Server |
| `/faq_remove` | Remove an FAQ entry by number (see `/faq_list`) | Manage Server |
| `/faq_list` | List all FAQ entries | Everyone |

## Project structure

```
bot/
  main.py       # entry point
  commands.py   # slash command definitions
  matcher.py    # embedding + LLM matching logic
  storage.py    # load/save/add/remove/edit qa_pairs.json
  config.py     # env var loading, fails loudly if keys are missing
data/
  qa_pairs.json # FAQ data store (gitignored)
tests/
  test_matcher.py
```

## Setup

```powershell
git clone <repo-url>
cd askflow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your own values:

```
DISCORD_BOT_TOKEN=your_token_here
GROQ_API_KEY=your_key_here
CONFIDENCE_THRESHOLD=0.75
```

Run the bot from the project root:

```powershell
python -m bot.main
```

> Must be run as a module (`-m bot.main`), not `python bot.py` — there is no root-level entry file.

## Architecture notes / tradeoffs

- **JSON file storage instead of a database.** `storage.py` handles all reads/writes to `data/qa_pairs.json`. FAQ volume per server is small and doesn't need relational queries or concurrent write handling — a database would add operational overhead without a real benefit at this scale.
- **Confidence threshold is configurable, not hardcoded.** `config.py` reads `CONFIDENCE_THRESHOLD` from `.env` with a fallback default of `0.75`, so it can be tuned per deployment without a code change.
- **Two-stage matching (embeddings + LLM) instead of embeddings alone.** Embedding similarity alone was prone to matching topically-related-but-wrong FAQs. Adding an LLM confirmation step trades a small amount of latency for meaningfully better precision.
- **Admin-gated write commands.** `/faq_add`, `/faq_edit`, and `/faq_remove` require `Manage Server` permission; `/faq_list` is left open since it's read-only. A custom error handler catches permission failures and returns a clean message instead of a raw stack trace.

## Testing

A starter test suite exists in `tests/test_matcher.py`, currently covering paraphrase matching against the embedding layer. Run with:

```powershell
pytest
```

Not yet covered: LLM confirmation gating, threshold rejection behavior, input validation, and permission checks — planned next.

## Security

- API keys loaded via `python-dotenv`; the bot fails loudly on startup (`config.py`) if `DISCORD_BOT_TOKEN` or `GROQ_API_KEY` are missing.
- Input length limits enforced on FAQ questions (300 chars) and answers (1500 chars).
- Dependencies audited with `pip-audit`.

## Status

Actively maintained, tested end-to-end in a live Discord server. Not yet deployed for 24/7 uptime — deferred until there's a paying client requiring it.

## Roadmap

- [ ] Expand test coverage: LLM confirmation, threshold rejection, input validation, permission checks
- [ ] Deploy to a persistent host for public availability
- [ ] VPS hosting for 24/7 uptime (once needed)