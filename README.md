# Module 7 Week B — Integration Task: Summarization & Integrated Evaluation Report

This is the starter repo for the Module 7 Week B Integration Task. **The integrated evaluation report you produce here is the M7 deliverable.**

The full integration guide is at <a href="https://levelup-applied-ai.github.io/aispire-14005-pages/modules/module-7/496c1c2b" target="_blank">the integration guide page</a> — read it first.

## Quick start

```bash
pip install -r requirements.txt
make summarize    # runs full pipeline; first run downloads ~250 MB
```

The first call to `pipeline("summarization", ...)` downloads the model. Plan ~3 minutes for the first run; subsequent runs use cached weights. The full evaluation on 120 articles completes in ~6–8 minutes on CPU after the model is cached.

## Model & Results

- **Model ID:** `sshleifer/distilbart-cnn-6-6`
- **Corpus:** 120-article subset of tech/entertainment news from `data/tech_news_articles.csv`
- **Re-run Command:** `make summarize`
- **Results:** 
  - **ROUGE-1:** 0.3692
  - **ROUGE-2:** 0.1580
  - **ROUGE-L:** 0.2670

### Evaluation Methodology

The evaluation was performed on a curated subset of 120 tech and entertainment news articles. Each article in this subset has a corresponding human-written reference summary provided by CNN editors. The summarization process utilizes the `sshleifer/distilbart-cnn-6-6` model, which is a distilled version of the BART model fine-tuned on the CNN/DailyMail dataset. 

The pipeline generates summaries using deterministic beam search (4 beams, no sampling) to ensure reproducibility. Each generated summary is then compared against its reference summary using the ROUGE metric (Recall-Oriented Understudy for Gisting Evaluation). We report ROUGE-1 (unigram overlap), ROUGE-2 (bigram overlap), and ROUGE-L (longest common subsequence), with stemming enabled to allow for better matching of word variants.

The results indicate a strong performance in capturing the core content of the articles, as evidenced by the ROUGE-1 score of ~0.37. The ROUGE-L score of ~0.27 suggests that the model maintains reasonable structural alignment with the reference summaries.

## What you will produce

Committed:
- `summarize.py` — your implementation
- `README.md` — documented model id, corpus version, and re-run command (this file)
- `summary_predictions.csv` — 120 rows with reference, predicted, and per-summary ROUGE
- `summary_metrics.json` — aggregate ROUGE-1/2/L F1
- `integrated-evaluation-report.md` — six-section integrated report (the M7 deliverable).

**No model file** — pre-trained model loads from Hugging Face Hub at runtime.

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
