# bot

A tiny, self-contained **rule-based chatbot** with a modern web UI, a JSON API,
and a command-line interface. It has no external service dependencies, so it runs
entirely offline.

## Features

- Rule-based conversation engine (`bot/engine.py`): greetings, farewells, the
  current time, an `echo` command, and safe arithmetic (e.g. `2 + 2 * 3`).
- FastAPI web app (`bot/app.py`) serving a single-page chat UI at `/` and a JSON
  API at `/api/chat`.
- Interactive CLI (`bot/cli.py`).
- Full `pytest` test-suite and `ruff` linting.

## Requirements

- Python 3.10+ (developed and tested on 3.12)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt   # runtime + dev tools
```

> On a fresh Debian/Ubuntu machine you may first need the venv module:
> `sudo apt-get install -y python3.12-venv`. The Cloud Agent environment does
> this automatically via `.cursor/install.sh`.

## Run the web app

```bash
uvicorn bot.app:app --host 0.0.0.0 --port 8000
```

Then open http://localhost:8000 and chat with the bot.

API example:

```bash
curl -s -X POST localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "2 + 2 * 3"}'
# {"reply":"2 + 2 * 3 = 8","intent":"math"}
```

## Run the CLI

```bash
python -m bot.cli                # interactive session
python -m bot.cli "what time is it?"   # single reply
```

## Develop

```bash
ruff check .        # lint
python -m pytest    # run tests
```

## Project layout

```
bot/
  engine.py     # rule-based chat engine
  app.py        # FastAPI web app + JSON API
  cli.py        # command-line interface
  static/       # web UI (HTML/CSS/JS)
tests/          # pytest suite
.cursor/        # Cloud Agent environment config + install script
```
