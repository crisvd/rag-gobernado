# Architecture

## Request flow

```mermaid
flowchart TD
    U[User + role from IdP] --> Q[Question]
    Q --> G1{Injection in question?}
    G1 -- yes --> R1[Refuse: refused_injection]
    G1 -- no --> P[Strip PII]
    P --> RET[Retrieve over the per-role index]
    RET --> SAN[Sanitise chunks: drop instruction-like sentences]
    SAN --> G2{Confident? coverage ≥ 0.5 and ≥ 2 terms matched}
    G2 -- no --> R2[Refuse + hand off: refused_no_context]
    G2 -- yes --> GEN[Generator: extractive default / Ollama / Gemini]
    GEN --> G3{Cites at least one retrieved source, and none that does not exist?}
    G3 -- no --> R3[Refuse: refused_ungrounded]
    G3 -- yes --> A[Answer + citations]
    R1 --> LOG[(Audit log JSONL, PII masked)]
    R2 --> LOG
    R3 --> LOG
    A --> LOG
```

## Why authorisation happens before retrieval

```text
corpus ──► ACL filter by role ──► per-role BM25 index ──► top-k
 (all)      (deny by default)      (restricted chunks do
                                    not exist here)
```

If restricted chunks were retrieved and then "hidden" by the prompt, a prompt injection or a model slip could expose them, and their presence would still skew scores/statistics. Here a restricted chunk is never scored, never in a prompt, and never in the response. Each role gets its own index (IDF is computed only over permitted chunks).

## Components

| Module | Responsibility |
|--------|----------------|
| `corpus.py` | Parse markdown + front-matter ACL; chunk by section; reject documents with no ACL |
| `text.py` | Spanish normalisation, stopwords, prefix stemmer |
| `retriever.py` | Per-role BM25; returns score, term coverage, matched-term count |
| `guard.py` | Injection heuristics for questions and retrieved text |
| `pii.py` | RUT check-digit validation, masking, stripping |
| `providers.py` | Extractive / Ollama / Gemini generators; citation verification |
| `pipeline.py` | The ordered defences above; returns `Answer(decision, text, citations, flags)` |
| `audit.py` | Append-only JSONL, PII masked |
| `evals.py` | Dataset runner with pre-agreed thresholds; non-zero exit on failure |

## Decision codes
`answered` · `refused_no_context` (also used for "not permitted") · `refused_injection` · `refused_ungrounded`

## Production path (not implemented here)
- Roles from SSO claims; document ACLs synced from SharePoint/Drive permissions.
- Hybrid retrieval (BM25 + embeddings, e.g. pgvector) behind the same `Retriever` interface; re-run evals.
- Row-level security in the database as the authorisation boundary.
- Tracing (e.g. Langfuse), dashboards for refusal rate and hand-off queue age.
- Provider fallback and spend caps.
