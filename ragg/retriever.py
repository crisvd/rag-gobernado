"""BM25 retrieval with *authorisation applied before scoring*.

The index for a role only ever contains chunks that role may read, so a
restricted chunk can never be scored, returned, or leak through statistics.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from .corpus import Chunk
from .text import tokens

K1, B = 1.5, 0.75


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    coverage: float  # share of distinct query terms present in the chunk (0..1)
    matched: int = 0  # number of distinct query terms present


class _Index:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.docs = [Counter(tokens(c.title + " " + c.section + " " + c.text)) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = (sum(self.lens) / len(self.lens)) if self.lens else 0.0
        self.df: Counter = Counter()
        for d in self.docs:
            self.df.update(d.keys())

    def search(self, query: str, k: int) -> list[Hit]:
        q = list(dict.fromkeys(tokens(query)))
        if not q or not self.chunks:
            return []
        n, hits = len(self.chunks), []
        for chunk, d, ln in zip(self.chunks, self.docs, self.lens):
            score, present = 0.0, 0
            for term in q:
                f = d.get(term, 0)
                if not f:
                    continue
                present += 1
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                score += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * ln / self.avg))
            if score > 0:
                hits.append(Hit(chunk, score, present / len(q), present))
        hits.sort(key=lambda h: (h.coverage, h.score), reverse=True)
        return hits[:k]


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self._chunks = chunks
        self._by_role: dict[str, _Index] = {}

    def search(self, query: str, role: str, k: int = 3) -> list[Hit]:
        if role not in self._by_role:
            allowed = [c for c in self._chunks if role in c.acl]
            self._by_role[role] = _Index(allowed)
        return self._by_role[role].search(query, k)
