"""Finds the best guide (chunk) for a question, for one board."""
from __future__ import annotations

import difflib
from dataclasses import dataclass

from . import config
from .bm25 import BM25
from .loader import Chunk, Knowledge
from .templating import render_markdown
from .text import clean_for_index, correct_typos, expand, words

# Words that clearly belong to the RC-car topic even if no guide uses them.
EXTRA_DOMAIN_WORDS = {
    "robot", "car", "rc", "arduino", "esp32", "uno", "nano", "sensor", "motor", "wheel", "battery",
    "wire", "circuit", "code", "upload", "servo", "led", "resistor", "voltage", "gpio", "pin", "pwm",
    "bluetooth", "ultrasonic", "ir", "line", "obstacle", "l298n", "driver", "chassis", "breadboard",
    "jumper", "ground", "power", "voice", "phone", "robotic", "microcontroller", "board", "electronic",
    "hc05", "hcsr04", "ide", "sketch", "arduino", "engine", "drive", "steer", "speed", "track",
}


@dataclass
class Hit:
    chunk: Chunk
    score: float
    raw: float = 0.0
    direct: bool = False  # the student's text equals the chunk's suggested question


class Retriever:
    def __init__(self, kb: Knowledge):
        self.kb = kb
        self._index: dict = {}

    # ----------------------------------------------------------- index
    def _build(self, board_id: str):
        board = self.kb.board(board_id)
        chunks = self.kb.chunks_for(board_id)
        docs = []
        for c in chunks:
            body = render_markdown(c.body, board, self.kb)
            tokens = (
                words(c.title) * 3
                + words(" ".join(c.keywords)) * 3
                + words(c.ask) * 2
                + words(clean_for_index(body))
            )
            docs.append(tokens)
        bm = BM25(docs)
        domain = set(EXTRA_DOMAIN_WORDS)
        for c in chunks:
            domain.update(words(" ".join(c.keywords) + " " + c.title))
        self._index[board_id] = (bm, chunks, domain)
        return self._index[board_id]

    def _get(self, board_id: str):
        return self._index.get(board_id) or self._build(board_id)

    def reset(self):
        self._index.clear()

    # ----------------------------------------------------------- query
    def domain_words(self, board_id: str) -> set:
        return self._get(board_id)[2]

    def query_tokens(self, text: str, board_id: str) -> list[str]:
        bm, _, _ = self._get(board_id)
        return correct_typos(words(text), bm.vocab)

    def prepare(self, text: str, board_id: str) -> dict[str, float]:
        tokens = self.query_tokens(text, board_id)
        weights: dict[str, float] = {}
        for t in tokens:
            weights[t] = 1.0
        for t in expand(tokens):
            weights.setdefault(t, config.EXPANSION_WEIGHT)
        return weights

    # ----------------------------------------------------------- search
    def exact_ask(self, text: str, board_id: str) -> Chunk | None:
        """If the text is (almost) one of our suggested questions, return that guide."""
        _, chunks, _ = self._get(board_id)
        q = " ".join(words(text))
        if not q:
            return None
        best, best_ratio = None, 0.0
        for c in chunks:
            a = " ".join(words(c.ask))
            ratio = 1.0 if a == q else difflib.SequenceMatcher(None, a, q).ratio()
            if ratio > best_ratio:
                best, best_ratio = c, ratio
        return best if best_ratio >= 0.93 else None

    def search(
        self,
        text: str,
        board_id: str,
        feature: str | None = None,
        kind: str | None = None,
        k: int = config.TOP_K,
    ) -> list[Hit]:
        bm, chunks, _ = self._get(board_id)
        weights = self.prepare(text, board_id)
        raw = bm.scores(weights)
        hits = []
        for chunk, r in zip(chunks, raw):
            if r <= 0:
                continue
            score = r
            if feature and chunk.feature == feature:
                score *= 1 + config.FEATURE_BOOST
            if kind and chunk.kind == kind:
                score *= 1 + config.KIND_BOOSTS.get(kind, config.KIND_BOOST)
            hits.append(Hit(chunk=chunk, score=score, raw=r))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]
