"""BM25 search written in plain Python (no numpy, no internet, tiny memory)."""
from __future__ import annotations

import math
from collections import Counter


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.4, b: float = 0.75):
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.n = len(docs)
        self.lengths = [len(d) for d in docs]
        self.avgdl = (sum(self.lengths) / self.n) if self.n else 0.0
        self.tf = [Counter(d) for d in docs]
        self.df: Counter = Counter()
        for d in docs:
            for term in set(d):
                self.df[term] += 1
        self.vocab = set(self.df)

    def idf(self, term: str) -> float:
        n_t = self.df.get(term, 0)
        return math.log(1 + (self.n - n_t + 0.5) / (n_t + 0.5))

    def scores(self, query_weights: dict[str, float]) -> list[float]:
        """query_weights: {word: weight}. Returns one score per document."""
        result = [0.0] * self.n
        for term, weight in query_weights.items():
            if term not in self.df:
                continue
            idf = self.idf(term)
            for i, tf in enumerate(self.tf):
                f = tf.get(term)
                if not f:
                    continue
                norm = f + self.k1 * (1 - self.b + self.b * self.lengths[i] / (self.avgdl or 1))
                result[i] += weight * idf * (f * (self.k1 + 1)) / norm
        return result
