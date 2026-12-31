# How AI was used in this repository

This project was built with an AI assistant (Claude, Anthropic); the commit history declares it with `Co-Authored-By` trailers.

**What the AI did:** co-authored every commit: the retrieval, the defences, the fictional corpus, the evaluation cases, the tests and the documentation.

**What AI does at runtime:** nothing by default. The answer is assembled from sentences copied from permitted documents, so no model call is made. Ollama and Gemini adapters exist as an option; in this repository they are tested only with a fake transport.

**How correctness is checked, independently of who wrote the code:** 24 tests, and an evaluation gate of 38 cases with thresholds that fails CI if one is missed. The cases were written alongside the system and some came from bugs they exposed, so the gate protects against regressions; it is not independent validation (see the README). If you are evaluating this repository, run `python -m unittest discover -s tests -t .` and `python -m ragg.evals`, read `ragg/pipeline.py`, and ask the owner to walk through a refusal live.
