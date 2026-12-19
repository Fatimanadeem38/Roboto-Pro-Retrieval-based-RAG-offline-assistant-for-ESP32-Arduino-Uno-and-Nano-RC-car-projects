"""Small text tools: clean, split into words, stem, expand with synonyms, fix typos.

Pure Python (no extra packages), so the chatbot installs fast and works offline.
"""
from __future__ import annotations

import difflib
import re
from typing import Iterable

# Written forms people use -> one clean form (done BEFORE splitting into words).
PHRASES = [
    (r"hc[\s\-_]?sr[\s\-_]?0?4\b", " hcsr04 "),
    (r"\bhc[\s\-_]?0?5\b", " hc05 "),
    (r"\bhc[\s\-_]?0?6\b", " hc06 "),
    (r"\bl[\s\-_]?298n?\b", " l298n "),
    (r"\besp[\s\-_]?32\b", " esp32 "),
    (r"\bh[\s\-_]bridge\b", " hbridge "),
    (r"\b3\.3\s?v(olts?)?\b", " 3v3 "),
    (r"\b5\s?v(olts?)?\b", " 5v "),
    (r"\b12\s?v(olts?)?\b", " 12v "),
    (r"\bi[\s\-_]?r\b", " ir "),
    (r"\bline[\s\-_]?follow\w*", " line follow "),
    (r"\bin[\s\-_]?([1-4])\b", r" in\1 "),
    (r"\ben[\s\-_]?([ab])\b", r" en\1 "),
    (r"\bvoice[\s\-_]?control\w*", " voice control "),
    (r"\bdon'?t\b", " do not "),
    (r"\bdoesn'?t\b", " does not "),
    (r"\bwon'?t\b", " will not "),
    (r"\bcan'?t\b", " cannot "),
    (r"\bisn'?t\b", " is not "),
    (r"\bnot\s+working\b", " not working fix "),
]
_PHRASES = [(re.compile(p, re.I), r) for p, r in PHRASES]

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "am", "do", "does", "did", "doing",
    "i", "me", "my", "mine", "we", "our", "you", "your", "it", "its", "to", "of", "in", "on", "at",
    "for", "with", "and", "or", "but", "so", "if", "then", "this", "that", "these", "those", "can",
    "could", "would", "should", "will", "shall", "may", "might", "how", "what", "why", "when", "where",
    "which", "who", "whom", "please", "pls", "tell", "show", "give", "want", "need", "get", "make",
    "use", "using", "there", "here", "some", "any", "about", "from", "up", "out", "also", "just",
    "like", "much", "many", "very", "too", "hi", "hello", "hey", "ok", "okay", "again", "into",
    "has", "have", "had", "let", "lets", "us", "them", "they", "he", "she", "his", "her", "by",
    "as", "than", "over", "after", "before", "still", "really", "bit", "little", "sir", "bro",
    "everything", "something", "anything", "nothing", "best", "world", "good", "bad", "new", "old",
}

# Words that mean the same thing for our car -> shorter forms (applied before stemming).
IRREGULAR = {
    "wiring": "wire", "wired": "wire", "wires": "wire",
    "connecting": "connect", "connected": "connect", "connection": "connect", "connections": "connect",
    "following": "follow", "follower": "follow", "follows": "follow", "followed": "follow",
    "avoidance": "avoid", "avoiding": "avoid", "avoided": "avoid",
    "controlled": "control", "controlling": "control", "controller": "control", "controls": "control",
    "moving": "move", "moves": "move", "movement": "move", "moved": "move",
    "calibration": "calibrate", "calibrating": "calibrate", "calibrated": "calibrate",
    "detection": "detect", "detecting": "detect", "detected": "detect", "detects": "detect",
    "reversed": "reverse", "reversing": "reverse", "reverses": "reverse",
    "uploaded": "upload", "uploading": "upload", "uploads": "upload",
    "pairing": "pair", "paired": "pair", "pairs": "pair",
    "powering": "power", "powered": "power", "powers": "power",
    "voltage": "voltage", "voltages": "voltage",
    "sensors": "sensor", "sensing": "sensor",
    "programming": "program", "programs": "program", "programmed": "program",
    "measuring": "measure", "measured": "measure", "measures": "measure", "measurement": "measure",
    "stopping": "stop", "stopped": "stop", "stops": "stop",
    "turning": "turn", "turned": "turn", "turns": "turn",
    "spinning": "spin", "spun": "spin", "spins": "spin",
    "resetting": "reset", "resets": "reset", "restarts": "restart", "restarting": "restart",
    "rebooting": "restart", "reboot": "restart", "reboots": "restart",
    "installing": "install", "installed": "install", "installation": "install",
    "testing": "test", "tested": "test", "tests": "test",
    "tuning": "tune", "tuned": "tune",
    "heating": "hot", "overheating": "hot", "heat": "hot", "warm": "hot",
    "speeds": "speed", "faster": "fast", "slower": "slow", "quicker": "fast",
    "ground": "ground", "grounds": "ground",
    "buying": "buy", "bought": "buy",
    "building": "build", "built": "build", "builds": "build",
    "starting": "start", "started": "start", "starts": "start", "beginning": "begin",
    "speaking": "speak", "spoken": "speak", "talking": "talk",
    "using": "use",
}

# After stemming, add these extra words to a QUESTION (half weight) so different words still match.
SYNONYMS = {
    "sonar": ["ultrasonic", "distance"],
    "hcsr04": ["ultrasonic"],
    "distance": ["ultrasonic"],
    "hurdle": ["obstacle"], "wall": ["obstacle"], "crash": ["obstacle"], "collision": ["obstacle"],
    "bump": ["obstacle"], "object": ["obstacle"],
    "infrared": ["ir"], "tcrt5000": ["ir"], "track": ["line"], "path": ["line"],
    "driver": ["l298n", "motor"], "l298": ["l298n"], "hbridge": ["l298n", "motor"],
    "wheel": ["motor"], "tire": ["motor"], "tyre": ["motor"], "gear": ["motor"],
    "mobile": ["phone"], "smartphone": ["phone"], "android": ["phone"], "iphone": ["phone", "android"],
    "microphone": ["voice"], "speech": ["voice"], "speak": ["voice"], "talk": ["voice"],
    "bt": ["bluetooth"], "hc05": ["bluetooth"], "hc06": ["bluetooth"], "wireless": ["bluetooth"],
    "sketch": ["code"], "program": ["code"], "script": ["code"], "ino": ["code"], "software": ["code"],
    "battery": ["power"], "lipo": ["battery", "power"], "cell": ["battery"], "18650": ["battery"],
    "gpio": ["pin"], "pinout": ["pin"], "terminal": ["pin"],
    "fast": ["speed"], "slow": ["speed"], "pwm": ["speed"], "analogwrite": ["speed", "pwm"],
    "broken": ["not", "work", "fix"], "dead": ["not", "work", "fix"], "fail": ["not", "work", "fix"],
    "bug": ["fix"], "error": ["fix"], "issue": ["fix"], "problem": ["fix"], "trouble": ["fix"],
    "burn": ["safety"], "smoke": ["safety"], "danger": ["safety"],
    "resistor": ["divider"], "3v3": ["voltage", "logic"], "5v": ["voltage", "logic"],
    "buy": ["parts"], "component": ["parts"], "material": ["parts"], "kit": ["parts"], "hardware": ["parts"],
    "install": ["setup"],
    "left": ["turn"], "right": ["turn"],
    "pair": ["connect", "phone"],
}

_WORD = re.compile(r"[a-z0-9]+")


def normalize(text: str) -> str:
    """Lower-case and clean spelling variants such as 'HC-SR04' or 'ESP 32'."""
    text = (text or "").lower().replace("’", "'")
    for pattern, repl in _PHRASES:
        text = pattern.sub(repl, text)
    return text


def stem(word: str) -> str:
    word = IRREGULAR.get(word, word)
    if len(word) <= 3 or word.isdigit():
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("sses", "ches", "shes", "xes")):
        return word[:-2]
    if word.endswith("ing") and len(word) > 5:
        base = word[:-3]
        if len(base) >= 3 and base[-1] == base[-2] and base[-1] not in "lsz":
            base = base[:-1]
        return base
    if word.endswith("ed") and len(word) > 4:
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def words(text: str) -> list[str]:
    """Normalized, stop-word-free, stemmed words."""
    out = []
    for w in _WORD.findall(normalize(text)):
        if w in STOPWORDS:
            continue
        out.append(stem(w))
    return out


def expand(tokens: Iterable[str]) -> list[str]:
    """Synonym words for a list of tokens (without duplicates of the originals)."""
    original = set(tokens)
    extra: list[str] = []
    for t in tokens:
        for s in SYNONYMS.get(t, []):
            s = stem(s)
            if s not in original and s not in extra:
                extra.append(s)
    return extra


def correct_typos(tokens: list[str], vocabulary: set[str]) -> list[str]:
    """Replace unknown words by the closest known word (e.g. 'ultrasnic' -> 'ultrasonic')."""
    fixed = []
    for t in tokens:
        if t in vocabulary or len(t) < 6 or t.isdigit():
            fixed.append(t)
            continue
        close = difflib.get_close_matches(t, vocabulary, n=1, cutoff=0.84)
        fixed.append(close[0] if close else t)
    return fixed


def strip_code_fences(markdown: str) -> str:
    return re.sub(r"```.*?```", " ", markdown, flags=re.S)


def clean_for_index(markdown: str) -> str:
    """Remove code blocks and markdown marks so only readable words are indexed."""
    text = strip_code_fences(markdown)
    text = re.sub(r"[#*`|_>\-]+", " ", text)
    return text
