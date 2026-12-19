"""Reads a student's message and works out: small talk? which feature? what kind of help? which board?"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .loader import Knowledge
from .text import normalize, words

FEATURE_WORDS = {
    "manual_voice": {
        "bluetooth", "voice", "phone", "app", "remote", "command", "hc05", "hc06", "pair", "android",
        "speech", "microphone", "manual", "wireless", "mobile", "speak", "talk",
    },
    "obstacle": {
        "ultrasonic", "obstacle", "avoid", "hcsr04", "sonar", "trig", "echo", "hurdle", "distance",
        "collision", "crash", "wall", "object", "obstacles",
    },
    "line": {"line", "follow", "ir", "infrared", "track", "black", "tcrt5000"},
    "motors": {
        "motor", "l298n", "driver", "wheel", "ena", "enb", "in1", "in2", "in3", "in4", "pwm",
        "direction", "hbridge", "speed",
    },
}

KIND_PATTERNS = [
    ("code", r"\b(code|sketch|program|script|ino|arduino ide|source)\b"),
    ("troubleshoot", r"\b(not working|does not|do not|will not|cannot|fail\w*|error|problem|issue|fix|stuck|wrong|broken|dead|nothing happens|no response|restart|reset|resets|not respond\w*|not moving|not detect\w*|not show\w*|hot|smoke|burn\w*|does nothing|do nothing|nothing|backwards?|reverse[ds]?|opposite|not turning|not rotating|too late|always 0|shows 0|zero)\b"),
    ("parts", r"\b(parts?|components?|materials?|buy|kit|shopping)\b"),
    ("logic", r"\b(logic|decision|algorithm|truth table|rules)\b"),
    ("wiring", r"\b(wir(e|es|ing|ed)|connect\w*|pins?|port|plug|circuit|diagram|schematic|where does)\b"),
    ("setup", r"\b(install|setup|set up|calibrat\w*|getting started|get started|begin|pair\w*|first step)\b"),
    ("concept", r"^(what is|what are|what's|how does|how do .* work|how it works|explain|why|difference|tell me about)"),
]

GREETING = re.compile(r"^(hi|hello|hey|hii+|salam|assalam\w*|aoa|good (morning|afternoon|evening)|yo|sup)\b[\s!.,?]*$", re.I)
THANKS = re.compile(r"^(thanks?|thank you|thankyou|thx|ty|shukriya|jazak\w*|great|awesome|nice|perfect|cool|got it|ok(ay)?|alright)\b[\s\w!.,]{0,25}$", re.I)
HELP = re.compile(r"^(help( me)?|what can you (do|help( me)? with)|what do you do|who are you|how can you help( me)?|what are you)\b[\s\w!.,?]{0,20}$", re.I)
BYE = re.compile(r"^(bye|goodbye|see you|see ya|good night|take care|allah hafiz|khuda hafiz)\b[\s\w!.,]{0,20}$", re.I)


@dataclass
class Intent:
    smalltalk: str | None = None  # "greeting" | "thanks" | "bye" | "help"
    feature: str | None = None
    kind: str | None = None
    board: str | None = None


def detect_board(text: str, kb: Knowledge) -> str | None:
    lowered = normalize(text)
    found = []
    for board in kb.boards.values():
        for alias in board.aliases + [board.id]:
            alias_n = normalize(alias).strip()
            if re.search(r"\b" + re.escape(alias_n) + r"\b", lowered):
                found.append(board.id)
                break
    return found[0] if len(found) == 1 else None  # two boards named -> unclear


def detect_feature(tokens: list[str]) -> str | None:
    scores = {f: sum(1 for t in tokens if t in ws) for f, ws in FEATURE_WORDS.items()}
    best = max(scores.values(), default=0)
    if best == 0:
        return None
    winners = [f for f, s in scores.items() if s == best]
    return winners[0] if len(winners) == 1 else None


def detect_kind(text: str) -> str | None:
    lowered = normalize(text).strip()
    for kind, pattern in KIND_PATTERNS:
        if re.search(pattern, lowered):
            return kind
    return None


def parse(message: str, kb: Knowledge) -> Intent:
    text = (message or "").strip()
    intent = Intent()
    if GREETING.match(text):
        intent.smalltalk = "greeting"
        return intent
    if HELP.match(text):
        intent.smalltalk = "help"
        return intent
    if BYE.match(text):
        intent.smalltalk = "bye"
        return intent
    if THANKS.match(text):
        intent.smalltalk = "thanks"
        return intent
    toks = words(text)
    intent.board = detect_board(text, kb)
    intent.feature = detect_feature(toks)
    intent.kind = detect_kind(text)
    return intent
