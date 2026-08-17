"""A small, self-contained chatbot package.

The package exposes a rule-based :class:`~bot.engine.ChatBot` engine, a FastAPI
web application (:mod:`bot.app`), and a command-line interface (:mod:`bot.cli`).
"""

from bot.engine import ChatBot, Reply

__all__ = ["ChatBot", "Reply", "__version__"]

__version__ = "0.1.0"
