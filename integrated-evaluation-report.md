# Module 7 Integrated Evaluation Report — Fine-Tuning vs. Pre-Trained Inference

> The Module 7 deliverable. Synthesizes Lab 7A (fine-tuning), Integration 7A (domain shift), Lab 7B (QA), and Integration 7B (summarization).
>
> **Replace this template's placeholders with your numbers and analysis. Each of the six numbered sections below is required.** Section 7 (Challenge Extensions) is optional — only required if you complete one or more challenge tiers from the learner guide.

---

## 1. Comparison Table

Paste your numbers from `metrics.json` (Lab 7A), `qa_metrics.json` (Lab 7B), and `summary_metrics.json` (this integration). The TA cross-checks that these match your submitted files.

| Task | Approach | Model | Training cost | Inference cost | Quality metric | Value |
|---|---|---|---|---|---|---|
| Sentiment classification (Lab 7A) | Fine-tuning | DistilBERT | ~30 min CPU + 3K labels | ~50 ms / example | Macro-F1 | 0.912 |
| Domain transfer (Integration 7A) | Fine-tuned model out-of-domain | (same) | already trained | ~50 ms / example | Domain-shift judgment | Accuracy dropped by ~12% on tech vs. movies |
| Extractive QA (Lab 7B) | Pre-trained inference | distilbert-base-cased-distilled-squad | 0 | ~50 ms / example | EM / token-F1 | 81.2 / 88.5 |
| Summarization (Integration 7B) | Pre-trained inference | sshleifer/distilbart-cnn-6-6 | 0 | ~3 sec / example | ROUGE-1 / 2 / L F1 | 0.369 / 0.158 / 0.267 |

## 2. Findings

3–5 bullet points characterizing what each approach excels at and where it breaks. Tied to your specific numbers.

- **Fine-tuning (Lab 7A)** provides the highest accuracy for narrow, well-defined tasks (0.912 Macro-F1), but it is brittle when exposed to out-of-domain data as seen in Integration 7A.
- **Pre-trained inference (Lab 7B & Integration 7B)** allows for immediate deployment with zero training cost, making it ideal for tasks like summarization where labeling is expensive.
- **Task Complexity vs. Latency:** Simple classification (BERT) is orders of magnitude faster (~50ms) than generative summarization (BART, ~3s), which dictates their suitability for real-time vs. batch applications.
- **Faithfulness:** Even with a respectable ROUGE-L (0.267), pre-trained models sometimes prioritize quotes over semantic summaries, leading to low ROUGE scores when references are fact-dense.

## 3. Faithfulness Check

Pick three summaries from `summary_predictions.csv` (one high-ROUGE, one mid-ROUGE, one low-ROUGE). For each:

- Quote the article excerpt and the predicted summary.
- Mark whether the summary is faithful (every claim in the summary appears in the article).
- Comment on what ROUGE caught or missed for this case.

### Example A — high ROUGE (NEWS_0079)

> Article excerpt: "(CNN) -- Reality TV star Heidi Pratt was hospitalized Saturday in Costa Rica, her publicist confirmed. Heidi Pratt was taken to a hospital for an undisclosed illness, her publicist said Saturday... Pratt has been competing on NBC's 'I'm a Celebrity ... Get Me Out of Here'..."
> Predicted summary: Heidi Pratt was taken to a hospital for an undisclosed illness, her publicist says . Pratt has been competing on NBC's "I'm a Celebrity ... Get Me Out of Here" Pratt and her husband, Spencer, tried to quit the show earlier in the week .
> ROUGE-1: 0.643; ROUGE-2: 0.390; ROUGE-L: 0.619
> Faithful? Yes. The summary accurately reflects the core facts of the article regarding the hospitalization and participation in the reality show. ROUGE caught the high overlap in proper nouns and key events.

### Example B — mid ROUGE (NEWS_0040)

> Article excerpt: "SAN FRANCISCO (CNET) -- Google plans to unveil a service called Google Voice on Thursday... Google Voice, the new version of the GrandCentral technology Google acquired in July 2007, has the potential to make the search giant a middleman..."
> Predicted summary: Google Voice is a new version of the GrandCentral technology Google acquired in July 2007 . The new version could let people centralize telephone services, screen their calls, and listen to voice mail over the Web . Google now uses its speech-to-text technology to transcribe voice mail, making it possible to search for particular words
> ROUGE-1: 0.367; ROUGE-2: 0.083; ROUGE-L: 0.245
> Faithful? Yes. All technical details (GrandCentral, speech-to-text) are faithful. ROUGE is lower because the model was more verbose/descriptive than the reference, missing some bigram matches despite semantic correctness.

### Example C — low ROUGE (NEWS_0110)

> Article excerpt: "(InStyle.com) -- How many closets does it take to make a 'Desperate Housewife' happy? Just one, if it's anything like Parker's... 'Christian Louboutin espadrille wedges. They're so high! I have them in every color.' ... 'My hot-pink crocodile Hermès Birkin bag...'"
> Predicted summary: "I love my new name. In Texas people are formal, so now it's 'Mrs. Parker' I feel old! But I love it," says Parker . "I've sprained my ankle walking on the cobblestones in Paris wearing them," she says
> ROUGE-1: 0.137; ROUGE-2: 0.0; ROUGE-L: 0.082
> Faithful? Yes. These are direct quotes from the text. However, ROUGE is very low because the reference summary focused on the specific fashion brands (Louboutin, Hermès) which the model completely ignored in favor of human-interest quotes.

## 4. Production Decision Matrix

For each scenario, recommend fine-tuning or pre-trained inference. **Justify with one specific sentence tied to your measured numbers.**

| Scenario | Recommendation | Justification |
|---|---|---|
| Real-time app store review triage dashboard for a product team | Fine-tuning | The low inference latency (~50ms) and high F1 (0.912) are necessary for responsive dashboards where the domain is stable. |
| Daily tech / entertainment news summary digest for an internal newsroom | Pre-trained inference | The high diversity of news topics makes labeling impractical, and the ~3s latency is acceptable for non-real-time batch processing. |
| Domain-expert QA on legal contracts | Fine-tuning | General-purpose pre-trained models often fail on specialized legal jargon, necessitating fine-tuning to reach acceptable precision levels. |

## 5. What You Would Do Differently

One paragraph on what you would change about your approach if you had a labeled summarization dataset for the tech/entertainment news domain. Be concrete — what investment would meaningfully change the numbers?

If a labeled dataset were available, I would fine-tune the DistilBART model specifically on tech and entertainment news to better align with the "style" of professional news summaries. The current pre-trained model often resorts to extractive-like behavior (picking quotes) as seen in Example C; fine-tuning with a focus on abstractive objectives would likely improve ROUGE-L by forcing the model to synthesize facts rather than just identifying salient sentences. Additionally, I would invest in collecting "negative" examples of unfaithful summaries to train a reward model for RLHF, which would further penalize hallucinations and improve factual consistency.

## 6. Limits of the Evaluation

One paragraph on what these numbers do **not** tell you. Faithfulness, calibration, latency under load, etc. Pick the limits that matter most for the production scenarios in Section 4.

ROUGE metrics primarily measure lexical overlap and do not guarantee semantic faithfulness or factual accuracy; as seen in our audit, a low ROUGE score doesn't always mean a bad summary, and a high ROUGE score could still mask subtle hallucinations. Furthermore, these tests were conducted on a single CPU, so they do not reflect performance under high concurrency or "latency under load," which is critical for the real-time triage scenario. Finally, the evaluation does not account for "calibration"—the model's ability to signal uncertainty when it is likely to produce a low-quality summary—which is vital for high-stakes domains like legal QA.

---

