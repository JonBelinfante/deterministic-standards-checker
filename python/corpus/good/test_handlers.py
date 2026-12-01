# python-kind: test
from l07_handlers import Handlers
import pytest


def test_a_registered_command_runs():
    handlers = Handlers()
    handlers.register("shout", str.upper)
    assert handlers.run("shout", "hi") == "HI"


def test_a_name_cannot_be_taken_twice():
    handlers = Handlers()
    handlers.register("shout", str.upper)
    with pytest.raises(ValueError, match="already registered"):
        handlers.register("shout", str.lower)


def test_an_unknown_command_is_an_error():
    with pytest.raises(KeyError, match="whisper"):
        Handlers().run("whisper", "hi")
