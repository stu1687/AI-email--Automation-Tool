# AI Email Automation

Reads unread emails via IMAP, generates context-aware replies using Claude, and sends via SMTP (or saves as drafts for review).

## Folder Structure
```
01-ai-email-automation/
├── app/
│   ├── __init__.py
│   ├── config.py          # env/settings loader
│   ├── email_client.py    # IMAP fetch + SMTP send
│   ├── ai_responder.py    # LLM reply generation
│   ├── models.py          # data classes
│   └── main.py            # orchestration loop
├── tests/
│   └── test_ai_responder.py
├── .env.example
├── requirements.txt
└── README.md
```

## Run
```bash
pip install -r requirements.txt
cp .env.example .env   # fill credentials
python -m app.main
```

## How it works
1. `email_client.py` connects via IMAP, pulls unread messages.
2. `ai_responder.py` sends the email + context to Claude with a prompt template, gets a draft reply.
3. `main.py` loop auto-sends via SMTP or saves draft to `drafts/` (`AUTO_SEND=false`).
4. Runs on a polling interval — swap for IMAP IDLE or a cron job in production.

## Professional/Production Notes
- **Structured logging** via `structlog` (JSON logs, contextual fields) instead of print statements.
- **Custom exceptions** (`exceptions.py`) for domain-specific failure modes.
- **Retry with backoff** (`tenacity`) on flaky network/external-API calls.
- **Linting & type checking**: `ruff` + `mypy`, configured in `pyproject.toml`.
- **CI**: GitHub Actions workflow (`.github/workflows/ci.yml`) runs lint, type-check, and tests on every push/PR.
- **Dev dependencies** isolated in `requirements-dev.txt` (`pip install -r requirements-dev.txt`).
- **Docker**: containerized via `Dockerfile` (and `docker-compose.yml` where a DB/service is involved).
