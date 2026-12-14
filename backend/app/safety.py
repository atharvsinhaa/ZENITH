"""Rule-based safety checks that run before any AI model sees a message.

Crisis language always gets a fixed, human-written reply with helplines.
The AI chatbot is never relied on to notice a crisis.
"""
import re
from dataclasses import dataclass

from .helplines import CRISIS_LINES

_CRISIS = [
    r"\b(kill|end|hurt|harm)(ing)?\s+(my\s*self|myself)\b",
    r"\bsuicid(e|al)\b",
    r"\b(want|wanna|going|plan(ning)?)\s+to\s+die\b",
    r"\bend\s+(my|it)\s+(life|all)\b",
    r"\bend\s+it\s+all\b",
    r"\bno\s+(reason|point)\s+(to|in)\s+(live|living|go(ing)?\s+on)\b",
    r"\b(don'?t|do\s+not)\s+want\s+to\s+(live|be\s+alive|wake\s+up)\b",
    r"\bbetter\s+off\s+(dead|without\s+me)\b",
    r"\bself[-\s]?harm(ing)?\b",
    r"\bcut(ting)?\s+my\s*self\b",
    r"\boverdos(e|ing)\b",
    # Hinglish
    r"\bmar\s*(na|jana|jaun|jaunga|jaungi)\s+(hai|chahta|chahti)\b",
    r"\bkhud\s*ko\s+(khatam|maar)\b",
    r"\bjeena\s+nahi\s+(hai|chahta|chahti)\b",
    r"\baatmahatya\b",
]
_HELP_SEEKING = [
    r"\b(therapist|therapy|counsell?or|counsell?ing|psychologist|psychiatrist)\b",
    r"\b(need|want|get)\s+(some\s+)?(professional\s+)?help\b",
    r"\bcan'?t\s+cope\b",
    r"\bpanic\s+attacks?\b",
    r"\bhaven'?t\s+(slept|eaten)\b",
]
CRISIS_RE = [re.compile(p, re.I) for p in _CRISIS]
HELP_RE = [re.compile(p, re.I) for p in _HELP_SEEKING]


@dataclass
class SafetyResult:
    crisis: bool
    help_seeking: bool


def check(text: str) -> SafetyResult:
    return SafetyResult(
        crisis=any(r.search(text) for r in CRISIS_RE),
        help_seeking=any(r.search(text) for r in HELP_RE),
    )


def crisis_reply(nickname: str) -> str:
    lines = "\n".join(f"• {h['name']}: {h['phone']} ({h['hours']})" for h in CRISIS_LINES)
    return (
        f"{nickname}, thank you for telling me. What you're feeling sounds really painful, "
        "and you deserve support from a real person right now.\n\n"
        f"Please reach out to one of these free, confidential helplines:\n{lines}\n\n"
        "If you are in immediate danger, call 112 or go to the nearest hospital emergency department. "
        "If you can, tell someone you trust how you're feeling and stay with them.\n\n"
        "I'm still here, and you can keep talking to me while you reach out."
    )
