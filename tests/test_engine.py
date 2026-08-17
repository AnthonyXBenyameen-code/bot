import pytest

from bot.engine import ChatBot


@pytest.fixture()
def bot() -> ChatBot:
    return ChatBot(seed=1234)


def test_empty_message(bot: ChatBot) -> None:
    assert bot.reply("").intent == "empty"
    assert bot.reply("   ").intent == "empty"


@pytest.mark.parametrize("text", ["hi", "Hello there", "hey bot", "YO"])
def test_greeting(bot: ChatBot, text: str) -> None:
    assert bot.reply(text).intent == "greeting"


@pytest.mark.parametrize("text", ["bye", "goodbye!", "see you later"])
def test_farewell(bot: ChatBot, text: str) -> None:
    assert bot.reply(text).intent == "farewell"


def test_identity(bot: ChatBot) -> None:
    reply = bot.reply("what is your name?")
    assert reply.intent == "identity"
    assert bot.name in reply.text


def test_time(bot: ChatBot) -> None:
    reply = bot.reply("what time is it?")
    assert reply.intent == "time"
    assert "UTC" in reply.text


def test_echo(bot: ChatBot) -> None:
    reply = bot.reply("echo: hello world")
    assert reply.intent == "echo"
    assert reply.text == "hello world"


@pytest.mark.parametrize(
    ("expr", "expected"),
    [("2 + 2", "4"), ("2 + 2 * 3", "8"), ("(1 + 2) * 3", "9"), ("10 / 4", "2.5")],
)
def test_math(bot: ChatBot, expr: str, expected: str) -> None:
    reply = bot.reply(expr)
    assert reply.intent == "math"
    assert reply.text.endswith(expected)


def test_math_via_calc_prefix(bot: ChatBot) -> None:
    reply = bot.reply("calc: 7 * 6")
    assert reply.intent == "math"
    assert reply.text.endswith("42")


def test_math_divide_by_zero(bot: ChatBot) -> None:
    reply = bot.reply("1 / 0")
    assert reply.intent == "math"
    assert "valid arithmetic" in reply.text


def test_fallback(bot: ChatBot) -> None:
    assert bot.reply("qwerty asdf zxcv").intent == "fallback"


def test_seed_is_deterministic() -> None:
    a = ChatBot(seed=7).reply("hello").text
    b = ChatBot(seed=7).reply("hello").text
    assert a == b
