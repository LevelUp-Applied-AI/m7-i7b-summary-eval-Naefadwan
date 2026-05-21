# Summarize-then-QA — Trade-Off Analysis Memo

## 1. Test Set Design

- **Total questions:** 20
- **Article types chosen:** 12 long tech/entertainment news articles (estimated 885–910 tokens each, all above the DistilBERT QA context limit of ~384 tokens). Topics span African elections and mobile phones (NEWS_0144), Internet resilience (NEWS_0368), opera obituaries (NEWS_0982), Murdoch paywalls (NEWS_0337), Google–Microsoft competition (NEWS_0628), Iraq refugees (NEWS_0147), UK phone hacking (NEWS_0559), and global-health mobile surveys (NEWS_0222).
- **Question types:** 8 factual (years, counts, durations, percentages), 7 entity-attribution (people, organizations, products), 3 causal (“why” / design rationale), 2 comparative/contextual. **7 questions** target evidence in later paragraphs (Q03–Q04, Q09, Q12, Q15–Q17, Q20) to stress chunking vs. summary compression.
- **Why these choices:** The stretch compares full-article QA with overlap chunking against summarize-then-QA. Questions only matter if (a) articles exceed `max_chunk`, forcing Strategy A to chunk, and (b) some answers sit where summarization often drops detail. Mixing top-of-article facts (Q05, Q08, Q10) with mid/late facts (Q03, Q09, Q20) makes faithfulness failures measurable instead of anecdotal.

## 2. Strategy A Results — QA on the Full Article (with Chunking)

- **Aggregate EM:** 0.50; **Aggregate F1:** 0.63 (`n` = 20)
- **Where Strategy A wins:** **Q01** (Senegal elections), **Q04** (Council for a Community of Democracies), **Q05** (`90 minutes` Twitter outage), **Q06** (Department of Defense), **Q09** (Philippines), **Q10** (`47 percent` profit slide), **Q11** (Joshua Benton), **Q12** (`$85 million` Globe loss), **Q14** (Bing). Chunking surfaced mid-article entities (Q04, Q11) and late I-Report geography (Q09) that summaries dropped.
- **Where Strategy A loses:** **Q02** predicted `Robert Mugabe` instead of `Kofi Annan` (distractor entity in an election chunk). **Q03** missed `parallel reporting` entirely. **Q07** returned `nuclear attack` vs. gold `catastrophic disasters` (related but not exact). **Q16**–**Q17** on Iraq refugees predicted `375` (U.S. resettlement admissions) instead of `4.2 million` / `58 percent`—chunk-level QA latched onto a nearby number. **Q15** and **Q19** had partial F1 at best (`$9.3 billion`, currency formatting).

## 3. Strategy B Results — QA on the Summary

- **Aggregate EM:** 0.15; **Aggregate F1:** 0.15 (`n` = 20)
- **Where Strategy B wins:** Only **Q02** (Kofi Annan), **Q08** (Pavarotti age `71`), and **Q16** (`4.2 million` displaced)—3/20 EM = 1. **Q16** is notable: the summary preserved the headline displacement statistic while Strategy A’s chunked QA returned `375`.
- **Where Strategy B loses:** **Q01** (`African` vs. `Senegal`), **Q05** (`90 minutes` lost despite lede placement), **Q10** (`advertising revenues` vs. `47 percent`), **Q06** (`Twitter` vs. Department of Defense). On this run, lede-aligned questions did **not** reliably favor Strategy B (Q05/Q10 failed). Strategy A F1 exceeds Strategy B by **0.48** on this set.

## 4. Faithfulness Analysis (Strategy B)

**Example: Q03 — Zimbabwe election delay**

> **Article (excerpt):** “Parallel reporting was important in Zimbabwe. It kept them from coming straight out and reporting a false result.”
>
> **Summary (distilbart, ~120 tokens):** Lead-focused on African mobile phones, Senegal 2006, and election transparency—no Zimbabwe parallel-reporting sentence.
>
> **Question:** Why did Robert Mugabe delay announcing Zimbabwe election results?  
> **Strategy A prediction:** `positive developments brought by cell phones and other communication technology`  
> **Strategy B prediction:** `lack of some other technologies`  
> **Gold:** `parallel reporting`
>
> **What was lost in summarization:** The Zimbabwe-specific mechanism (parallel reporting of local vote counts) was compressed out of the summary. Strategy B never saw `parallel reporting`; Strategy A also failed here because a high-scoring generic “cell phones” span in an earlier chunk outranked the correct late-article window—illustrating both summarization loss and chunk-ranking noise.

## 5. Recommendation

| Use Strategy A when… | Use Strategy B when… |
|---|---|
| Article **> 384 tokens** (all 12 test articles) and measured **Strategy A F1 − Strategy B F1 ≥ 0.10** on your eval set (here **0.48**) | Article **> 384 tokens**, question targets a **headline statistic** preserved in the summary, **and** Strategy B EM = 1 on that qid (only **15%** EM here—3/20 rows) |
| Answer location unknown or mid/late in document (Q04, Q09, Q11, Q12) | You accept **≥ 35%** lower F1 vs. Strategy A for fewer QA forward passes (1 summary + 1 QA vs. ~3 chunk QA calls per article) |

**Justification:** Measured on this 20-row harness (DistilBERT QA + distilbart-cnn-6-6, `max_chunk=384`, overlap 64, `max_summary_length=120`): Strategy A **EM 0.50 / F1 0.63** vs. Strategy B **EM 0.15 / F1 0.15**. Default to **Strategy A** for extractive QA over long news articles. Consider Strategy B only after per-article validation shows the gold span appears in the generated summary (as with **Q16**); do not assume lede questions (Q05, Q10) are safe—both missed under B in this run.
