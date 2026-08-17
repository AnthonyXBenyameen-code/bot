"""Rule-based chatbot engine.

The engine is intentionally dependency-free so it can be unit tested and reused
from both the web app and the CLI. Rules are evaluated in order; the first rule
whose pattern matches the (normalized) user message wins.
"""

from __future__ import annotations

import random
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from re import Pattern


@dataclass
class Reply:
    """A single bot reply.

    ``intent`` names the rule that produced the reply, which is handy for tests
    and for the API response so callers can see how a message was classified.
    """

    text: str
    intent: str


ResponseFn = Callable[[re.Match[str]], str]


@dataclass
class Rule:
    intent: str
    pattern: Pattern[str]
    respond: ResponseFn


@dataclass
class ChatBot:
    """A deterministic-ish rule-based chatbot.

    A random seed can be supplied to make replies fully deterministic, which the
    test-suite relies on.
    """

    name: str = "Botty"
    seed: int | None = None
    _rng: random.Random = field(init=False, repr=False)
    _rules: list[Rule] = field(init=False, repr=False, default_factory=list)

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)
        self._rules = self._build_rules()

    def _choose(self, options: list[str]) -> str:
        return self._rng.choice(options)

    def _build_rules(self) -> list[Rule]:
        def rule(intent: str, pattern: str, respond: ResponseFn) -> Rule:
            return Rule(intent, re.compile(pattern, re.IGNORECASE), respond)

        # Order matters: more specific command-style rules are evaluated before
        # broad keyword rules so that e.g. "echo: hello" is not caught by the
        # greeting rule.
        return [
            rule(
                "echo",
                r"^\s*echo[:\s]+(?P<text>.+)$",
                lambda m: m.group("text").strip(),
            ),
            rule(
                "math",
                r"^\s*calc\b[:\s]*(?P<expr>.+)$|(?P<expr2>[-+/*().\d\s]+[-+/*][-+/*().\d\s]+)$",
                self._maybe_eval_math,
            ),
            rule(
                "identity",
                r"\b(who are you|your name|what are you)\b",
                lambda m: f"I'm {self.name}, a tiny rule-based chatbot.",
            ),
            rule(
                "help",
                r"\b(help|what can you do|commands)\b",
                lambda m: (
                    "I can greet you, tell the time, echo text, and evaluate simple "
                    "math like '2 + 2 * 3'. Try me!"
                ),
            ),
            rule(
                "time",
                r"\b(time|date|day)\b",
                lambda m: (
                    "It is "
                    + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                    + "."
                ),
            ),
            rule(
                "greeting",
                r"\b(hi|hello|hey|howdy|hola|yo)\b",
                lambda m: self._choose(
                    [
                        f"Hi there! I'm {self.name}. How can I help?",
                        f"Hello! {self.name} here. What can I do for you?",
                        "Hey! Ask me the time, do some math, or just say hi.",
                    ]
                ),
            ),
            rule(
                "farewell",
                r"\b(bye|goodbye|see you|farewell|later)\b",
                lambda m: self._choose(["Goodbye!", "See you later!", "Take care!"]),
            ),
            rule(
                "thanks",
                r"\b(thanks|thank you|thx|cheers)\b",
                lambda m: self._choose(["You're welcome!", "Anytime!", "Happy to help!"]),
            ),
        ]

    _SAFE_MATH = re.compile(r"^[-+*/().\d\s]+$")

    def _maybe_eval_math(self, match: re.Match[str]) -> str:
        expr = match.group("expr") or match.group("expr2") or ""
        expr = expr.strip()
        if not expr or not self._SAFE_MATH.match(expr):
            return "I can only evaluate simple arithmetic with + - * / and parentheses."
        try:
            # Only arithmetic characters are allowed through, so eval here is
            # constrained to a safe grammar (no names, no calls).
            result = eval(expr, {"__builtins__": {}}, {})  # noqa: S307
        except (SyntaxError, ZeroDivisionError, ValueError, TypeError):
            return "That doesn't look like valid arithmetic."
        return f"{expr} = {result}"

    def reply(self, message: str) -> Reply:
        """Return the bot's :class:`Reply` for ``message``."""

        text = (message or "").strip()
        if not text:
            return Reply("Say something and I'll do my best to help!", intent="empty")

        for r in self._rules:
            match = r.pattern.search(text)
            if match:
                return Reply(r.respond(match), intent=r.intent)

        return Reply(
            self._choose(
                [
                    "I'm not sure I follow. Type 'help' to see what I can do.",
                    "Hmm, I didn't get that. Try 'help'.",
                ]
            ),
            intent="fallback",
        )
