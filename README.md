# Module 7 Week B — Integration Task: Summarization & Integrated Evaluation Report

This is the starter repo for the Module 7 Week B Integration Task. **The integrated evaluation report you produce here is the M7 deliverable.**

The full integration guide is at <a href="https://levelup-applied-ai.github.io/aispire-14005-pages/modules/module-7/496c1c2b" target="_blank">the integration guide page</a> — read it first.

## Quick start

```bash
pip install -r requirements.txt
make summarize    # runs full pipeline; first run downloads ~250 MB
```

The first call to `pipeline("summarization", ...)` downloads the model. Plan ~3 minutes for the first run; subsequent runs use cached weights. The full evaluation on 120 articles completes in ~6–8 minutes on CPU after the model is cached.

## Implementation

**Summarization model:** [`sshleifer/distilbart-cnn-6-6`](https://huggingface.co/sshleifer/distilbart-cnn-6-6) (DistilBART, CNN/DailyMail fine-tune). Loaded at runtime via Hugging Face `pipeline("summarization", ...)`. Generation is deterministic: `do_sample=False`, `num_beams=4`, `max_length=120`, `min_length=30`.

**Corpus:** 120-article evaluation subset from [glnmario/news-qa-summarization](https://huggingface.co/datasets/glnmario/news-qa-summarization) (CNN tech/entertainment slice, March 2026 course snapshot). Full 1,033-article pool in `data/tech_news_articles.csv`; references in `data/tech_news_summaries_reference.csv`.

**Re-run (full integration eval):**

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
make summarize          # writes summary_predictions.csv + summary_metrics.json
```

From repo root with an existing venv: `make summarize` or `python summarize.py`. First run downloads ~250 MB of weights; ~6–8 minutes on CPU for 120 articles after cache (faster on GPU).

**Thursday stretch (summarize-then-QA):** `python stretch/thursday/pipeline_compose.py` — uses DistilBERT QA (`distilbert-base-cased-distilled-squad`) plus the same distilbart summarizer; writes `stretch/thursday/compose_predictions.csv` and `compose_metrics.json`.

## What you will produce

Committed:
- `summarize.py` — summarization pipeline implementation
- `README.md` — model, corpus, and re-run documentation (this file)
- `summary_predictions.csv` — 120 rows with reference, predicted, and per-summary ROUGE
- `summary_metrics.json` — aggregate ROUGE-1/2/L F1
- `integrated-evaluation-report.md` — six-section integrated report (the M7 deliverable). Includes an optional Section 7 (Challenge Extensions) for learners completing challenge tiers — see the integration's learner guide.

**No model file** — pre-trained models load from Hugging Face Hub at runtime.

## Data

- `data/tech_news_articles.csv` — 1,033 tech / entertainment / digital-culture news articles, curated from <a href="https://huggingface.co/datasets/glnmario/news-qa-summarization" target="_blank">glnmario/news-qa-summarization</a>. The full pool is here for inspection and stretch use; the integration evaluates on the 120-article subset that has reference summaries.
- `data/tech_news_summaries_reference.csv` — 120 reference summaries (one per evaluated article), shipped with the curated dataset (CNN editor-authored summaries from the source dataset).
- `data/tiny_articles_smoke.csv` + `data/tiny_refs_smoke.csv` — 3-row CI smoke fixtures (articles and references in separate files, matching the real-data schema).

## Make targets

```bash
make summarize    # full pipeline against the 120-article evaluation set
make smoke        # CI-only target — 3-row fixture
make clean        # remove generated outputs
```

## Submission

Open a Pull Request from your working branch into `main`. The autograder runs `make smoke` against the 3-row fixture and validates artifact schemas. PR description requirements are in the integration guide.

---

## License

This repository is provided for educational use only. See [LICENSE](LICENSE) for terms.

You may clone and modify this repository for personal learning and practice, and reference code you wrote here in your professional portfolio. Redistribution outside this course is not permitted.
