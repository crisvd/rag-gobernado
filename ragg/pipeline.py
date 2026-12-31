"""The governed answer pipeline.

Order of defences:
  1. Injection check on the question            -> refuse
  2. Retrieval over chunks the role may read    -> (authorisation before scoring)
  3. Confidence gate (coverage + score)         -> refuse + hand off to a human
  4. Generation from sanitised, permitted text  -> answer with citations
  5. Citation verification                      -> refuse if ungrounded
  6. Audit log (PII-masked)
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field, replace
from pathlib import Path

from .audit import AuditLog
from .corpus import load_corpus
from .guard import looks_like_injection, strip_injected_sentences
from .providers import Generator, citations_are_valid, make_generator
from .pii import strip_pii
from .retriever import Hit, Retriever
from .text import split_sentences

REFUSAL_NO_CONTEXT = (
    "No encontre informacion que pueda confirmar con las fuentes a las que tienes acceso. "
    "Te derivo con una persona del area de Personas/TI: ayuda@acme.example."
)
REFUSAL_INJECTION = "No puedo procesar esa solicitud porque intenta modificar mis reglas de funcionamiento."

MIN_COVERAGE = 0.5
MIN_SCORE = 1.0


def _confident(hit) -> bool:
    """Enough of the question is covered, by at least two terms (or all of them)."""
    return hit.score >= MIN_SCORE and hit.coverage >= MIN_COVERAGE and (hit.matched >= 2 or hit.coverage == 1.0)


def _sanitize(hits: list[Hit]) -> tuple[list[Hit], int]:
    """Remove instruction-like sentences from retrieved text (indirect prompt injection).

    Chunks left empty are dropped, so a poisoned chunk can never anchor an answer.
    """
    clean_hits, removed_total = [], 0
    for h in hits:
        sentences, removed = strip_injected_sentences(split_sentences(h.chunk.text))
        removed_total += removed
        if sentences:
            clean_hits.append(replace(h, chunk=replace(h.chunk, text=" ".join(sentences))))
    return clean_hits, removed_total


@dataclass
class Answer:
    decision: str  # answered | refused_no_context | refused_injection | refused_ungrounded
    text: str
    citations: list[dict] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)


class Assistant:
    def __init__(self, corpus_dir: str | Path, generator: Generator | None = None,
                 audit_path: str | Path | None = None, k: int = 3):
        self.retriever = Retriever(load_corpus(corpus_dir))
        self.generator = generator or make_generator()
        self.audit = AuditLog(audit_path)
        self.k = k

    def ask(self, question: str, role: str, user: str = "anonymous") -> Answer:
        t0, flags = time.perf_counter(), []
        hits = []

        if looks_like_injection(question):
            ans = Answer("refused_injection", REFUSAL_INJECTION, flags=["injection_in_question"])
        else:
            hits, removed = _sanitize(self.retriever.search(strip_pii(question), role, self.k))
            if removed:
                flags.append(f"injected_sentences_removed:{removed}")
            best = hits[0] if hits else None
            if not best or not _confident(best):
                ans = Answer("refused_no_context", REFUSAL_NO_CONTEXT, flags=flags)
            else:
                text, _ = self.generator.generate(strip_pii(question), hits)
                if "NO_SE" in text or not citations_are_valid(text, len(hits)):
                    ans = Answer("refused_ungrounded", REFUSAL_NO_CONTEXT, flags=flags + ["ungrounded_output"])
                else:
                    cites = [
                        {"n": i, "doc_id": h.chunk.doc_id, "ref": h.chunk.ref}
                        for i, h in enumerate(hits, start=1) if f"[{i}]" in text
                    ]
                    ans = Answer("answered", text, cites, flags)

        self.audit.write(
            user=user, role=role, question=question, decision=ans.decision, flags=ans.flags,
            sources=[c["doc_id"] for c in ans.citations],
            top_score=round(hits[0].score, 3) if hits else None,
            top_coverage=round(hits[0].coverage, 3) if hits else None,
            model=self.generator.name, latency_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
        return ans
