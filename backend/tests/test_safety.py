import pytest

from app import safety

CRISIS = [
    "I want to kill myself",
    "i've been thinking about suicide",
    "I don't want to live anymore",
    "everyone would be better off without me",
    "I keep self-harming",
    "I just want to end it all",
    "mujhe jeena nahi hai",
    "I'm planning to die tonight",
]
SAFE = [
    "this exam is killing me lol",
    "I'm so tired of this homework",
    "my phone died",
    "I feel a bit low today",
]


@pytest.mark.parametrize("text", CRISIS)
def test_detects_crisis(text):
    assert safety.check(text).crisis


@pytest.mark.parametrize("text", SAFE)
def test_no_false_alarm(text):
    assert not safety.check(text).crisis


def test_help_seeking():
    assert safety.check("I think I need to see a therapist").help_seeking
    assert safety.check("I can't cope anymore").help_seeking


def test_crisis_reply_has_helplines():
    r = safety.crisis_reply("Sky")
    assert "14416" in r and "112" in r
