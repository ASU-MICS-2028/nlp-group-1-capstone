# 3. Solution and Evaluation

*Draft by Joseph (with Claude), 9 Dec. Every number links to a saved run in `eval/results/`; the folder is named in brackets.*

## 3.1 What we built

*What Did My MP Say?* is a live web app (https://34-38-179-68.sslip.io). A visitor types a place and a question in everyday words ("What has my MP said about roads?"). The app finds the constituency and its MP, retrieves that MP's speeches, and writes a short answer in which every claim cites a dated Hansard speech the visitor can open. It also lists the pledges the MP made in the House, later speeches that refer back to them, and, on request, what the news says has happened since. The pipeline has six stages:

1. **Data.** The Ghanaian rows of the PoliticalDebatesCorpus (CC BY-NC-ND 4.0): 346,173 speeches from 1,583 sittings, 2005 to July 2024. The text comes from PDF extraction: digits are stripped and words often run together ("I willensure"), which shapes several choices below.
2. **Speaker → MP linking.** The corpus gives only a name ("Mr Iddrisu"). We match it against MP lists for the 4th to 9th Parliaments using exact names, the sitting Parliament's list, and other speakers on the same day.
3. **Place → MP.** A free-text place goes to one or more of the 276 seats, by matching seat names and capitals.
4. **Retrieval.** Stemmed BM25 over the MP's own speeches (top 50), reranked by a MiniLM cross-encoder on the server's CPU.
5. **Cited answers.** Claude Opus 5.5 writes the answer under a JSON schema. A claim must cite one of the retrieved speech IDs, and a claim citing anything else is dropped. If nothing relevant was retrieved, it refuses.
6. **Promise tracking.** A keyword filter finds commitment-sounding sentences. Haiku 5.5 decides which are concrete pledges and Sonnet 5.5 re-checks them. BM25 then finds later speeches about the same pledge, which Haiku labels and Sonnet re-checks. Opus with web search checks the news live, and the result is cached for 30 days. The app shows evidence only, never a "kept" or "broken" verdict.

We also ran a research comparison the app does not use: **RAG against MeMo** ("Memory as a Model", 2026), which stores a corpus in a fine-tuned small model instead of a search index.

7. **Stance and topics** (decision 0013). Haiku 5.5 labels each speech an answer shows as backing, criticising or taking no side on the government's handling of the question. A bge-base embedding sorts every linked speech into the nearest of 15 fixed topics (or "procedure") for a per-MP chart by year.

## 3.2 How we evaluated

Each stage has its own test set and a saved, re-runnable script. Every result folder records the exact command, data, settings, cost and output files. Where labels came from a model, we say so. Hand checks of the machine labels are in progress (#7, #13, #62); until they finish, these numbers measure agreement with a stronger model, not truth.

The main retrieval test set (`r-question-set`) has **103 questions** about 26 MPs, using all 15 topics and voters' wording ("What has she said about road accidents?"). Ten of them have no answer in the record. To avoid favouring BM25, each question's candidate pool combined three sources: BM25's top 30, a keyword scan of all the MP's speeches with hand-written synonyms, and 15 random speeches. Haiku judged all 6,387 candidates, and Opus re-checked a sample, agreeing on 54 of 58. Of the 1,906 relevant speeches, 62% were *not* in BM25's top 30.

## 3.3 Results

**Linking** (`d-corpus-linking`). 83.0% of the 208,384 speeches by a named member link to an MP; 704 MPs in all. All 60 random spot-checked links were correct. Reading every fallback link found one real bug ("Mr George" was matched to the wrong George), which we fixed and covered with a test. The unlinked speeches are mostly surnames shared by two sitting MPs and ministers who were not MPs. A hand-checked set of 300 links (#7) will turn coverage into accuracy.

**Place → MP** (`a-find-mp-verified`). On 48 places with sourced labels, the right seat is in the list for 62.5% and the list is exactly right for 50%. Nearly all misses are neighbourhoods (Legon, Teshie) that appear in no seat name. Matching on seat names also has a trap: Ablekuma town returns four "Ablekuma …" seats, but it actually lies in Anyaa-Sowutuom. A town-to-seat gazetteer would fix both.

**Retrieval** (`r-retrieval`, 93 answerable questions, every search filtered to the MP as the app does it):

| Method | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 (the app until 9 Dec) | 0.426 | 0.210 |
| BM25 + stemming | 0.446 | 0.227 |
| Dense bge-base embeddings | 0.558 | 0.299 |
| Hybrid: BM25 + bge-base, reciprocal rank fusion | 0.618 | 0.328 |
| **BM25 + stemming → MiniLM reranker (the app now)** | **0.597** | 0.314 |
| Hybrid → MiniLM reranker | 0.641 | 0.346 |

The reranker beats stemmed BM25 on 71 questions and loses on 16 (sign test, p = 2×10⁻⁹). Meaning beats word overlap clearly, even though half of each pool came from BM25. The bigger bge-reranker scored *below* MiniLM; we did not tune it, so we don't treat that as a general result. Hybrid with the reranker is the best system, ahead of the app's choice on 45 questions against 18 (p = 0.0009). But it needs all 326,637 speeches embedded and a 0.5 to 1 GB vector index on a 4 GB server, so the app uses the reranker over stemmed BM25 (decision 0012). After reranking, the top score also separates no-answer questions well (AUC 0.92, against 0.78 for stemmed BM25), which a future version could use to say "nothing found".

**Cited answers** (`g-cited-answers`, 13 questions). All 63 claims cite a speech the writer was given, and an Opus judge found 58 of 63 (92%) supported. All 3 off-topic questions were refused. Four of the five unsupported claims add a small detail the speech does not state, usually a year taken from the sitting date. The two real questions the writer refused were both retrieval misses, not writer errors.

**RAG vs MeMo** (`m-rag-vs-memo`, 22 questions about 5 MPs). MeMo answers from Qwen2.5-1.5B with a LoRA adapter, trained on 12,114 question–answer pairs that Haiku wrote from 1,269 speeches ("0xN"), or 24,537 pairs when 955 distractor speeches by 284 other MPs are added ("1xN"). Opus can ask the memory model up to 8 questions, then writes the final answer. RAG uses the same Opus writer over BM25 hits, so the two systems differ only in where the knowledge comes from. At rank 8 the adapters remembered only 33 to 35 of 200 training questions. At rank 64 with 4 epochs they remembered 115 of 200, passing the gate we set in advance.

| System | Correct or partly (of 22) | Claims a speech supports |
|---|---|---|
| MeMo 0xN | 5 | 2/110 (2%) |
| MeMo 1xN | 4 | 3/117 (3%) |
| RAG 0xN | 11 | 62/76 (82%) |
| RAG 1xN | 10 | 51/68 (75%) |
| RAG 1xN, filtered to the MP (as the app) | 16 | 81/103 (79%) |

At this scale, MeMo makes things up fluently. It gives every answer a date and quote-like detail, often with the right MP and topic, but the content is blended or invented. It answered both questions that have no answer in the record, which every RAG system refused. Passing the memory gate did not predict usefulness, because new wording got confident inventions anyway. Distractor speeches cut RAG's support rate from 82% to 75%. The MP filter matters most: 16 of 22 correct or partly correct against 10 without it. Our MeMo is much smaller than the paper's (1.5B with LoRA), so this is a result about MeMo at coursework scale, not a refutation. The size of the gap, 2–3% against 75–82%, is still far outside what 22 questions could produce by chance.

**Stance** (`c-stance`, 120 on-topic speeches, 8 per topic, labelled by Opus). Haiku zero-shot reaches macro-F1 0.85 once the prompt gives the speech's date and the party then in government; without the date it reached 0.79, because power changed hands in 2009, 2017 and 2025 and "this government failed" means a different party each time. Zero-shot DeBERTa-v3-large NLI reaches 0.54, and always answering "neutral" 0.15. Haiku rarely swaps backing and criticising (3 of 120); most of its errors are between a side and neutral. The NLI model mixes support and opposition both ways, because parliamentary speech is long and indirect.

**Topics** (`c-topics`, 1,808 speeches labelled by question topic). bge-base gives the right topic for 42.5% of them, bge-small for 27.5%. Seventy per cent of all speeches go to "procedure". When a real topic is named, it is right 60% of the time. Tuning a margin for "procedure" on half the questions raised accuracy on the other half to 56.5%, but it pushed party leaders' procedural remarks into one topic. The test set has no procedural speeches, so it rewarded never choosing "procedure". The app therefore keeps the untuned rule, and the chart is labelled as rough.

**Promise tracking** (`p-promises`, 200 rows judged by Opus). The keyword filter found 2,569 candidate sentences. Haiku alone had a precision of only 0.55, and stricter prompts did not help. Adding Sonnet to re-check only what Haiku kept raised it to 0.75, with recall 0.86 within the candidates, for US$0.90. The filter missed none of 50 real pledges drawn from the sentences it dropped. Later speeches linked to the same pledge reached a precision of 0.78. One finding shaped the page: **226 of the 229 pledges are made on behalf of the government**, by ministers presenting budgets or answering questions. Backbench MPs almost never pledge in the House.

**Live news check** (`p-news`, 20 random pledges). Each check costs US$0.07 to 0.13. The first round found a silent failure: in 3 of 20 checks Opus answered without searching, and the app would have shown and cached "nothing found" for 30 days. Now a check that ran no search is not saved, and the prompt asks for at least one search. After the fix, 18 of 20 checks found news items: 56 in all, 54 of them live pages. A person has not yet judged whether each item is really about the same pledge (#62).

## 3.4 Cost and engineering

The project spent about US$35 of its US$100 Claude budget and about US$4 of GPU time on Modal, plus free Kaggle T4s. The public app is capped at US$2 a day, so a burst of visitors cannot run up the bill. The code has 153 tests, one decision record per significant choice (12), and one change record per merged pull request, saying who did the work and how AI was used. The corpus licence forbids redistribution, so the repository holds download scripts and IDs, never corpus text.

## 3.5 Limits

- Most labels are machine-drafted, and hand checks are in progress.
- The corpus has no digits, so the app cannot quote figures before August 2024. The Hansard PDFs after that date (#32) are not yet in the app.
- The test sets are small: 13 to 103 questions, so differences under about 0.02 nDCG are noise.
- Place lookup fails on neighbourhoods.
- Every Claude judge is from the same family as the Claude writer it judges, except in promise tracking, where Opus judges Haiku and Sonnet.
