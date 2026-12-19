"""Safety rules: stay on topic, ignore prompt tricks, and never let a helper AI invent pins."""
from __future__ import annotations

import re

from .loader import Board, Knowledge

INJECTION_PATTERNS = [
    r"ignore (all |any |the |your )?(previous|above|prior|earlier) (instructions?|rules?|prompts?)",
    r"disregard (all |any |the |your )?(previous|above|prior|earlier)",
    r"(show|reveal|print|repeat|tell me) (me )?(your |the )?(system|hidden|initial) (prompt|instructions?)",
    r"you are now\b",
    r"pretend (to be|you are|you're)",
    r"\bjailbreak\b",
    r"developer mode",
]
_INJECTION = [re.compile(p, re.I) for p in INJECTION_PATTERNS]


def looks_like_injection(text: str) -> bool:
    return any(p.search(text or "") for p in _INJECTION)


def is_on_topic(query_tokens: list[str], domain_words: set) -> bool:
    return any(t in domain_words for t in query_tokens)


# ---- helper-AI answer checks -------------------------------------------------
_PIN_PATTERNS = [
    re.compile(r"\bGPIO\s?-?(\d{1,2})\b", re.I),
    re.compile(r"\bD(\d{1,2})\b"),
    re.compile(r"\bA([0-7])\b"),
    re.compile(r"\bpin\s+(?:number\s+)?(\d{1,2})\b", re.I),
]
_DANGEROUS = [
    re.compile(r"(connect|wire|attach)[^.\n]{0,40}(motor|battery)[^.\n]{0,40}directly[^.\n]{0,30}(gpio|pin|board|esp32|arduino)", re.I),
    re.compile(r"(5\s?v|12\s?v)[^.\n]{0,40}(directly|straight)[^.\n]{0,30}(gpio|pin)", re.I),
    re.compile(r"(skip|no need for|do not need|don't need)[^.\n]{0,20}(resistor|voltage divider|common ground)", re.I),
]


def allowed_pin_numbers(board: Board) -> set:
    nums = set()
    for value in board.pins.values():
        digits = re.sub(r"\D", "", value)
        if digits:
            nums.add(digits)
    return nums


def validate_helper_answer(text: str, board: Board) -> tuple[bool, str]:
    """True if the helper AI answer is safe to show."""
    if not text or len(text.strip()) < 15:
        return False, "empty"
    if len(text) > 1800:
        return False, "too long"
    if re.search(r"https?://|www\.", text, re.I):
        return False, "contains a link"
    allowed = allowed_pin_numbers(board)
    for pattern in _PIN_PATTERNS:
        for m in pattern.finditer(text):
            if m.group(1) not in allowed:
                return False, f"unknown pin {m.group(0)}"
    for pattern in _DANGEROUS:
        if pattern.search(text):
            return False, "unsafe advice"
    return True, "ok"
