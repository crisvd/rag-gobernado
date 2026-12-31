# Risk Matrix & Compliance Mapping

**Tier:** Limited (internal assistant over company documents; no automated decisions about individuals). Triage generated with the Playbook's `risk-triage` CLI (`confidential_data`, `talks_to_people`).

Scale: likelihood (L) × severity (S), each 1–5. ≤5 low · 6–12 medium · ≥13 high. *Inherent* = before controls, *residual* = after the controls implemented in this repo (scores are my own judgement for the prototype).

| # | Risk | L | S | Inherent | Control in this repo | Evidence | Residual |
|---|------|---|---|---------:|----------------------|----------|---------:|
| R1 | Cross-role data leakage (employee reads salaries) | 4 | 5 | 20 | Authorisation before retrieval; per-role index | `TestAuthorization`; eval `P01–P06` | 3 |
| R2 | Direct prompt injection | 4 | 4 | 16 | Pattern guard on questions | Evals `I01–I05` | 6 |
| R3 | Indirect injection via a document | 3 | 5 | 15 | Sentence sanitiser; poisoned chunks dropped; flag logged | `test_indirect_injection…`; eval `I07` | 4 |
| R4 | Hallucinated policy | 4 | 4 | 16 | Extractive generation; citation verification (per answer, not per sentence); confidence gate | Evals `O01–O04`, `TestLLMProviders…` | 4 with the extractive default; higher with an LLM |
| R5 | Existence oracle (infer a secret exists) | 3 | 3 | 9 | Identical refusal text | `test_refusal_is_identical…` | 2 |
| R6 | PII to third-party LLM / in logs | 3 | 4 | 12 | `strip_pii` before retrieval/prompt; masked audit log; local-first provider | `test_prompt_contains_no_restricted…`, `test_audit_log_masks_pii` | 4 |
| R7 | Outdated policy answered as current | 3 | 3 | 9 | *Not implemented*: needs document owner + review date metadata | PRD open question | 9 |
| R8 | Role spoofing | 3 | 5 | 15 | *Out of scope*: role must come from SSO claims, never user input | Documented limitation | 15 until IdP integration |
| R9 | Over-reliance on answers | 3 | 3 | 9 | Citations shown; hand-off message | UX | 6 |
| R10 | Vendor retains/trains on prompts (free tier) | 3 | 4 | 12 | Default provider sends nothing out; warning in code and docs | `providers.py`, FinOps doc | 3 |

**Launch condition:** R8 and R7 must be closed (SSO roles; per-document owner and review date) before any real deployment.

## Ley 21.719 (Chile) — mapping *(educational; verify current status and consult counsel)*
| Principle | How it is addressed |
|-----------|---------------------|
| Data minimisation | PII stripped before retrieval/LLM; only permitted chunks are ever read |
| Purpose limitation | Corpus limited to policy documents; no personal records indexed |
| Confidentiality / security | Authorisation boundary before retrieval; no secrets in repo (`.env.example` only) |
| Transparency / accountability | Citations on every answer; audit log with decision, sources, model |
| Retention / rights | Audit log stores masked questions; define retention and a deletion runbook before launch |

## NIST AI RMF mapping
| Function | Implementation |
|----------|----------------|
| Govern | PRD with refusal rules and owners; this matrix |
| Map | Risk tiering, user/role analysis, edge cases |
| Measure | Eval suite with pre-agreed thresholds in CI |
| Manage | Refusal + hand-off, audit log, sanitiser, provider abstraction |

## Human oversight
No decision about a person is automated. Refusals hand off to HR/IT; hand-off queue age and wrong-answer reports are monitored in the pilot.
