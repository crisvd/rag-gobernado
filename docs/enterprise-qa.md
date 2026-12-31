# What Companies Ask, Require and Need to Understand

## Security & access control

| Question | Answer | Honest gap |
|----------|--------|------------|
| Can an employee see confidential documents through the chatbot? | No: authorisation happens **before retrieval**. Each role has its own index containing only the chunks it may read; restricted text is never scored, prompted or returned | Role must come from SSO claims; here it is passed in |
| Can the model be tricked into revealing them? | The model never sees them for that user. Injection in the question is blocked; injected sentences inside documents are removed | Pattern-based detection is incomplete; the structural control is what protects |
| Can a user learn that a confidential document exists? | The refusal text for "not allowed" and "does not exist" is identical (tested) | Latency or error differences could still leak in a real deployment |
| Where does data go? | Default: nowhere (in-process, no LLM). Ollama: your machine. Gemini free tier: Google, **test data only** | A paid tier with DPA/no-training terms or a self-hosted model is needed for real data |
| What is logged? | JSONL: role, masked question, decision, sources, scores, model, latency. RUTs, e-mails and phones are masked | No tamper-proofing; define retention |

## Quality & trust

| Question | Answer | Honest gap |
|----------|--------|------------|
| Does it hallucinate? | The default generator only copies sentences from retrieved text. With an LLM, answers without valid citations are refused, but an invented sentence next to a cited one is not detected | Citations prove *grounding*, not *truth*: an outdated document still produces a confident wrong answer |
| How do we measure quality? | 38 eval cases (answerable, permission traps, out-of-scope, injection) with thresholds set in advance, gated in CI | Small set built alongside the system: a regression gate, not independent validation |
| What happens on a question it can't answer? | Refuses and hands off to a person | Lexical search misses synonyms, so some valid questions are refused (fail-safe) |
| How do we improve it? | Add real questions to the eval set; add embeddings/hybrid search behind the same `Retriever` and re-run the evals | Needs real, anonymised question logs |

## Compliance (Chile)

| Topic | Position |
|-------|----------|
| Ley 21.719 | Minimisation (PII stripped before retrieval/LLM), confidentiality (authorisation boundary), traceability (audit log). Define retention and a deletion path. *Verify the law's current status; consult counsel* |
| Automated decisions | The assistant informs policy; it does not decide about individuals |
| Transparency | Show citations; consider an "AI assistant" notice |

## Rollout & operations

| Question | Answer |
|----------|--------|
| How do we roll it out? | Shadow mode (staff compare), then one department, then expand only if the KPIs hold (see the PRD) |
| Who maintains the documents? | A named owner per document with a review date. This is **not implemented** yet and is the main residual risk (stale policies) |
| What does it cost? | $0 as shipped; see [FinOps](finops-costs.md) for LLM scenarios |
| How does it integrate? | Replace `load_corpus` with SharePoint/Drive ingestion that copies ACLs; role from SSO; hybrid retrieval behind `Retriever` |
| What if we change the model? | Pin versions; the eval gate must pass; every change is logged |

## Things a good PM/architect should be able to explain
1. Why access control belongs in retrieval, not in the prompt.
2. What RAG is, and why grounding does not equal correctness.
3. Why the system refuses instead of guessing, and how the confidence gate works.
4. What direct vs. indirect prompt injection are and how each is handled.
5. Why the eval thresholds are fixed before running, and why 100% on a small set proves little.
6. How you would extend it to embeddings without losing the permission guarantees.
