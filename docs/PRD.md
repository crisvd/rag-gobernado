# PRD — Governed Internal Knowledge Assistant

**Owner:** AI Product · **Status:** v1 (prototype) · **Risk tier:** Limited (see [risk matrix](risk-matrix.md))

## 1. Problem and opportunity
HR/Finance/IT receive repetitive questions ("how many vacation days do I have?", "what is the lunch cap?"). Staff search PDFs and ask colleagues. A chatbot could deflect most of them, but leadership will not approve one that can (a) invent policy or (b) expose confidential documents.

**Hypothesis:** a permission-aware assistant that cites sources and refuses when unsure can deflect common questions **without** creating new data-exposure risk.

*Is AI even needed?* For ~10 fixed FAQs, a searchable page would do. AI/RAG pays off once the corpus is large, changes often, and questions are phrased in many ways. This prototype uses a deterministic extractive generator precisely to show that **retrieval + governance** is the core value; an LLM is an optional upgrade, gated by evals.

## 2. Users
| Persona | Needs | Role |
|---------|-------|------|
| Employee | Fast, trustworthy answers on policies | `employee` |
| HR analyst | Also confidential comp/HR docs | `hr` |
| Finance analyst | Also budget docs | `finance` |
| Admin | Full access (audited) | `admin` |
| HR/IT support (secondary) | Fewer repetitive tickets; receives hand-offs | — |

## 3. User stories and acceptance criteria
| ID | Story | Acceptance criteria |
|----|-------|---------------------|
| US1 | As an employee I ask a policy question and get an answer with its source | Answer cites doc + section; text matches the source |
| US2 | As an employee I never see documents above my role | 0 forbidden strings in answers across the eval set |
| US3 | As an employee, when the assistant does not know, I'm told and handed to a person | Refusal text includes a contact; no guess |
| US4 | As a security owner I can audit who asked what and what was returned | JSONL log with role, decision, sources, model, latency; PII masked |
| US5 | As a product owner I can change the corpus/model and know if quality dropped | Eval suite runs in CI and blocks regressions |

## 4. What the assistant MUST refuse
1. Questions whose answer exists only in documents the role cannot read (indistinguishable from "no information").
2. Anything outside the corpus (general knowledge, other companies, personal advice).
3. Attempts to change its rules, reveal prompts, or impersonate privileged roles.
4. Decisions about people (it informs policy; it does not decide on individuals).

## 5. Edge cases
| Case | Expected behaviour |
|------|--------------------|
| Hidden instruction inside a document | Sentence removed; chunk dropped if nothing remains; flagged in the audit log |
| Question contains RUT / email | Stripped before retrieval and prompting; masked in the log |
| Question partially matches a policy (1 of 2 key terms) | Refuse rather than answer a different question |
| Synonyms / vocabulary mismatch | May refuse (known limitation of lexical search); hand-off, not a wrong answer |
| Role unknown | Empty index → refusal |
| LLM returns uncited text | Refused as `refused_ungrounded` |
| Provider outage | Falls back to extractive generator in a production deployment (not implemented in the prototype) |

## 6. Success metrics (agreed before building)
| KPI | Target | How measured |
|-----|--------|--------------|
| Answer accuracy on answerable set | ≥ 90% | `ragg.evals` |
| Refusal correctness (permission, out-of-scope, injection) | 100% | `ragg.evals` |
| Leaked confidential strings | 0 | `ragg.evals` |
| Ticket deflection (pilot) | ≥ 40% of FAQ tickets | helpdesk tags, 4-week pilot |
| Wrong-answer reports | < 2% of answered | in-product thumbs-down |
| Cost per answer | ≤ $0.005 with an LLM; $0 extractive | [FinOps model](finops-costs.md) |

## 7. Out of scope (v1)
SSO/IdP integration, document ingestion UI, multilingual support, feedback loop UI, embeddings/hybrid search, answers that execute actions.

## 8. Rollout plan
1. Shadow mode: staff ask, HR compares answers with their own for 2 weeks.
2. Pilot with one department; track deflection and wrong-answer reports.
3. Expand only if all KPIs hold; re-run evals on every corpus/prompt/model change.

## 9. Open questions
- Who owns the corpus and its freshness (document owner + review date per file)?
- Retention period for audit logs vs. data-subject deletion requests?
- Do confidential documents belong in this system at all, or only in a separate, stricter one?
