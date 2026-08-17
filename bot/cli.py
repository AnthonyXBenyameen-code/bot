"""Interactive command-line interface for the chatbot.

Usage::

    python -m bot.cli            # start an interactive chat session
    python -m bot.cli "hello"    # get a single reply and exit
"""

from __future__ import annotations

import sys

from bot.engine import ChatBot


def run_once(bot: ChatBot, message: str) -> str:
    return bot.reply(message).text


def interactive(bot: ChatBot) -> int:
    print(f"{bot.name}: Hi! Type 'help' for ideas, or 'quit' to exit.")
    while True:
        try:
            message = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message.lower() in {"quit", "exit"}:
            break
        print(f"{bot.name}: {run_once(bot, message)}")
    print(f"{bot.name}: Goodbye!")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    bot = ChatBot()
    if argv:
        print(run_once(bot, " ".join(argv)))
        return 0
    return interactive(bot)


if __name__ == "__main__":
    raise SystemExit(main())
