# FinOps — Cost Model

## Today: $0
The default extractive generator uses no model and no network. Retrieval is in-process BM25. Infra cost is whatever runs a Python process.

## If you switch on an LLM

**Formula**

```text
cost / answer = (input_tokens × price_in + output_tokens × price_out) / 1,000,000
monthly cost  = cost / answer × questions / month
```

**Assumptions for one answer** (measure your own with the audit log)

| Item | Tokens |
|------|-------:|
| System instruction | ~120 |
| 3 retrieved chunks (~80 words each, Spanish) | ~500 |
| Question | ~25 |
| **Input total** | **~650** |
| Answer with citations | ~80 |

**Illustrative scenario**: 5,000 questions/month, 650 input + 80 output tokens each → 3.25 M input + 0.4 M output tokens per month.

| Option | Pricing assumption | Monthly cost |
|--------|--------------------|-------------:|
| Extractive (this repo) | none | **$0** |
| Ollama local | your own hardware | $0 marginal (electricity, GPU/CPU time) |
| Gemini free tier | free, rate-limited; **may use inputs to improve products** | $0, but not for personal/confidential data |
| Small paid model | e.g. $0.10 / 1M in, $0.40 / 1M out *(placeholder: check current price list)* | ≈ 3.25×0.10 + 0.4×0.40 = **≈ $0.49** |
| Mid-size paid model | e.g. $3 / 1M in, $15 / 1M out *(placeholder)* | ≈ 3.25×3 + 0.4×15 = **≈ $15.75** |

Prices are **placeholders to show the method**; they change often. Plug current vendor prices into the formula.

## Value side (ROI)
```text
hours saved / month = deflected_questions × minutes_per_question / 60
net value           = hours_saved × loaded_hourly_cost − (LLM cost + hosting + maintenance)
```
Example: 5,000 questions × 40% deflected × 6 min = 200 h/month. At a loaded cost of $12/h that is $2,400/month of staff time, against < $20 of model cost. The binding constraints are **quality and trust** (wrong answers cost more than the savings), not token price. That is why the evals gate the rollout.

## Levers
1. Smallest model that passes the evals.
2. Retrieve fewer/shorter chunks (every 100 input tokens avoided saves ~15% here).
3. Cache frequent questions (FAQs repeat heavily).
4. Spend cap and per-user rate limits (abuse protection).
5. Keep the provider interface abstract so switching is configuration, not a rewrite.

## Privacy and "free"
Free tiers frequently allow human review or training on inputs. Use them only with public data. For internal documents use a local model, or a paid tier with a DPA and no-training terms (see the vendor gates in the [AI Governance Playbook](https://github.com/crisvd/ai-governance-playbook)).
