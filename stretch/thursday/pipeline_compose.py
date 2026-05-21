"""
Module 7 Week B — Thursday Stretch (Honors): Summarize-then-QA.

Composes the Integration 7B summarizer with the Lab 7B QA pipeline. You will
need the QA pipeline + EM/F1 functions from your Lab 7B `lab.py` — copy them
into `qa_utils.py` here, or import them via a path stub (see TODO below).

Implement the four TODO functions; see the stretch page for full task description.
"""

import json
import os
import sys

import pandas as pd

# Repo root (parent of stretch/thursday) — paths work regardless of cwd
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STRETCH_DIR = os.path.join(REPO_ROOT, "stretch", "thursday")

# Import the integration's summarizer functions
sys.path.insert(0, REPO_ROOT)
import summarize  # noqa: E402

# QA pipeline + EM/F1 functions are NOT in this Integration 7B repo. Copy them
# from your Lab 7B `lab.py` into `stretch/thursday/qa_utils.py` so this script
# can import them. The autograder verifies these functions are callable; do not
# proceed without them.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import qa_utils  # noqa: E402  (provides build_qa_pipeline, predict_one, exact_match, token_f1, normalize_answer, get_qa_model_name)
except ImportError as e:
    raise ImportError(
        "qa_utils.py not found. Copy build_qa_pipeline, predict_one, exact_match, "
        "token_f1, normalize_answer, and get_qa_model_name from your Lab 7B lab.py "
        "into stretch/thursday/qa_utils.py."
    ) from e

CHUNK_OVERLAP = 64


def _tokenizer(qa):
    """Return the tokenizer attached to the QA pipeline."""
    return getattr(qa, "tokenizer", None) or qa.model.tokenizer


def _count_tokens(qa, text: str) -> int:
    return len(_tokenizer(qa).encode(text, add_special_tokens=False))


def _chunk_article(qa, article: str, max_chunk: int, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split article into overlapping token windows."""
    tokenizer = _tokenizer(qa)
    token_ids = tokenizer.encode(article, add_special_tokens=False)
    if len(token_ids) <= max_chunk:
        return [article]

    stride = max_chunk - overlap
    chunks = []
    start = 0
    while start < len(token_ids):
        window = token_ids[start : start + max_chunk]
        chunks.append(tokenizer.decode(window, skip_special_tokens=True))
        if start + max_chunk >= len(token_ids):
            break
        start += stride
    return chunks


def _predict_with_score(qa, question: str, context: str) -> tuple[str, float]:
    result = qa(question=question, context=context)
    return result["answer"], float(result["score"])


def qa_full_article(qa, question: str, article: str, max_chunk: int = 384) -> str:
    """
    Run QA over the full article, chunking with overlap when it exceeds max_chunk tokens.

    Returns the answer span from the highest-scoring chunk.
    """
    if _count_tokens(qa, article) <= max_chunk:
        return qa_utils.predict_one(qa, question, article)

    best_answer = ""
    best_score = -1.0
    for chunk in _chunk_article(qa, article, max_chunk):
        answer, score = _predict_with_score(qa, question, chunk)
        if score > best_score:
            best_score = score
            best_answer = answer
    return best_answer


def qa_via_summary(qa, summ, question: str, article: str, max_summary_length: int = 120) -> str:
    """
    Summarize the article first, then run QA on the summary.

    Returns the answer string. Uses Integration 7B's summarize_one (do_sample=False, num_beams=4).
    """
    summary = summarize.summarize_one(
        summ, article, max_length=max_summary_length, min_length=30
    )
    return qa_utils.predict_one(qa, question, summary)


def evaluate_strategies(qa, summ, test_set: pd.DataFrame, articles_df: pd.DataFrame) -> dict:
    """
    Run both strategies on every row of the test set; compute per-strategy EM/F1.

    Returns:
        {
          "strategy_a": {"em": float, "f1": float, "n": int},
          "strategy_b": {"em": float, "f1": float, "n": int},
          "predictions": [
            {qid, question, strategy_a_pred, strategy_b_pred, gold_answer,
             strategy_a_em, strategy_a_f1, strategy_b_em, strategy_b_f1},
            ...
          ],
        }
    """
    art_lookup = dict(
        zip(articles_df["article_id"].astype(str), articles_df["text"].astype(str))
    )
    predictions = []

    for _, row in test_set.iterrows():
        article = art_lookup[str(row["article_id"])]
        question = row["question"]
        gold = row["gold_answer"]

        strategy_a_pred = qa_full_article(qa, question, article)
        strategy_b_pred = qa_via_summary(qa, summ, question, article)

        predictions.append(
            {
                "qid": row["qid"],
                "question": question,
                "strategy_a_pred": strategy_a_pred,
                "strategy_b_pred": strategy_b_pred,
                "gold_answer": gold,
                "strategy_a_em": qa_utils.exact_match(strategy_a_pred, gold),
                "strategy_a_f1": qa_utils.token_f1(strategy_a_pred, gold),
                "strategy_b_em": qa_utils.exact_match(strategy_b_pred, gold),
                "strategy_b_f1": qa_utils.token_f1(strategy_b_pred, gold),
            }
        )

    n = len(predictions)
    return {
        "strategy_a": {
            "em": sum(p["strategy_a_em"] for p in predictions) / n,
            "f1": sum(p["strategy_a_f1"] for p in predictions) / n,
            "n": n,
        },
        "strategy_b": {
            "em": sum(p["strategy_b_em"] for p in predictions) / n,
            "f1": sum(p["strategy_b_f1"] for p in predictions) / n,
            "n": n,
        },
        "predictions": predictions,
    }


def main() -> None:
    """Load test set + articles, build pipelines, run both strategies, write artifacts."""
    test_set_path = os.path.join(STRETCH_DIR, "qa_test_set.csv")
    articles_path = os.path.join(REPO_ROOT, "data", "tech_news_articles.csv")
    preds_path = os.path.join(STRETCH_DIR, "compose_predictions.csv")
    metrics_path = os.path.join(STRETCH_DIR, "compose_metrics.json")

    test_set = pd.read_csv(test_set_path)
    articles_df = pd.read_csv(articles_path)

    qa = qa_utils.build_qa_pipeline(qa_utils.get_qa_model_name())
    summ = summarize.build_summarizer(summarize.get_summarizer_model_name())

    result = evaluate_strategies(qa, summ, test_set, articles_df)

    pred_df = pd.DataFrame(result["predictions"])
    pred_df.to_csv(preds_path, index=False)

    metrics = {
        "strategy_a": result["strategy_a"],
        "strategy_b": result["strategy_b"],
        "qa_model": qa_utils.get_qa_model_name(),
        "summarizer_model": summarize.get_summarizer_model_name(),
    }
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Strategy A (full-article QA) — EM={result['strategy_a']['em']:.4f}, F1={result['strategy_a']['f1']:.4f}")
    print(f"Strategy B (summarize-then-QA) — EM={result['strategy_b']['em']:.4f}, F1={result['strategy_b']['f1']:.4f}")


if __name__ == "__main__":
    main()
