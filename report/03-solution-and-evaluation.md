# 3. Solution and Evaluation

Every number comes from a saved, re-runnable run; its folder under `eval/results/` is named in brackets, with the command, data, settings and cost.

## 3.1 What we built

*What Did My MP Say?* is a live web app (https://34-38-179-68.sslip.io). A visitor types a place and a question in everyday words. The pipeline:

1. **Data.** The Ghanaian rows of the PoliticalDebatesCorpus (CC BY-NC-ND 4.0): 346,173 speeches from 1,583 sittings, 2005 to July 2024, whose PDF extraction lost all digits. For September 2024 to November 2026 we wrote our own parser for Parliament's 214 Daily Report PDFs, which keeps the numbers: 56,135 speeches (`d-hansard`).
2. **Speaker → MP linking.** A printed name ("Mr Iddrisu") is matched to MP lists for the 4th to 9th Parliaments by exact name, the sitting Parliament's list and other speakers that day. It links only when exactly one MP fits.
3. **Place → MP.** A town goes to its constituency through seat names, old seat names and a GeoNames town gazetteer.
4. **Retrieval.** Stemmed BM25 over that MP's speeches (top 50), reranked by a MiniLM cross-encoder on the server's CPU.
5. **Cited answers, checked.** Claude Opus 5.5 writes a short answer under a JSON schema; every claim must cite one of the retrieved speeches, or it is dropped. Then TypeSafe's Jev, a model from another company, reads each claim against the speech it cites: a claim the speech does not back is removed, and one that adds a detail is marked "partly" (decision 0017).
6. **Stance and topics.** Haiku 5.5 labels each speech shown as backing, criticising or taking no side on the government's handling of the question, told the date, the party in power, the speaker and the speaker's party. A bge-base embedding sorts speeches into 15 topics for a per-MP chart.
7. **Promise tracking.** A keyword filter finds commitment-like sentences; Haiku picks concrete pledges and Sonnet 5.5 re-checks them; BM25 finds later speeches about each pledge, labelled the same way; Opus with web search checks the news on request. The page shows evidence only, never a "kept" or "broken" verdict.

We also ran a research comparison the app does not use: RAG against MeMo (Section 3.3).

## 3.2 How we evaluated

Each stage has its own test set. Where labels came from a model we say so, and a person then checked the machine labels: two models from different companies (Claude and Jev) labelled every row, and a team member decided every disagreement, 55 rows in all (`j-jev-check`).

The retrieval test set (`r-question-set`) has **103 questions** about 26 MPs, covering all 15 topics in voters' wording ("What has she said about road accidents?"); ten have no answer in the record. To avoid favouring BM25, each candidate pool combined BM25's top 30, a keyword scan of all the MP's speeches and 15 random speeches. Haiku judged all 6,387 candidates; Opus agreed on 54 of 58 it re-checked, and a person agreed with Haiku on 43 of 50 random pairs. Of the 1,906 relevant speeches, 62% were *not* in BM25's top 30.

## 3.3 Results

**Linking** (`d-corpus-linking`, `d-hansard`, `d-link-check`). 83.0% of named-member speeches in the corpus and 88.9% in the Daily Reports link to an MP. A person checked 100 random links: all 97 that could be judged name the right MP. Reading every fallback link found one real bug ("Mr George" matched to the wrong George), now fixed and tested. Most unlinked speeches are surnames shared by two sitting MPs, which we leave unlinked on purpose.

**Place → MP** (`a-find-mp-gazetteer`, 48 places with sourced labels). The right seat is in the list for 81.2% of places, up from 62.5% with seat names alone; the list is exactly right for 52.1%, because old-Accra and old-Kumasi neighbourhoods return every seat of the old district (up to 15), shown as choices. Two places get only wrong seats, both on boundaries where sources disagree. Seven neighbourhoods (East Legon, Labadi, Sakumono and others) are still not found.

**Retrieval** (`r-retrieval`, 93 answerable questions, every search filtered to the MP as in the app):

| Method | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 | 0.426 | 0.210 |
| BM25 + stemming | 0.446 | 0.227 |
| Dense bge-base | 0.558 | 0.299 |
| Hybrid: BM25 + bge-base, reciprocal rank fusion | 0.618 | 0.328 |
| **BM25 + stemming → MiniLM reranker (the app)** | **0.597** | 0.314 |
| Hybrid → MiniLM reranker | 0.641 | 0.346 |

The reranker beats stemmed BM25 on 71 questions and loses on 16 (sign test, p = 2×10⁻⁹). Hybrid with the reranker is best (ahead of the app's choice on 45 questions against 18, p = 0.0009), but it needs every speech embedded and a 0.5–1 GB vector index on a 4 GB server, so the app uses the reranker over stemmed BM25 (decision 0012). 

**Cited answers** (`g-cited-answers`, `j-jev-check`, 13 questions). All 63 claims cite a speech the writer was given. A person judged 61 of 63 supported and 2 partly supported; the Opus judge had said 58, stricter about years implied by the sitting date. All 3 off-topic questions were refused. The live Jev check was tested by pairing each claim with its own speech and with a wrong one:

| Speech shown with the claim | Claims dropped (of 63) |
|---|---|
| The speech it really cites | 0 |
| A speech from a different question | 62 |
| A different speech on the same question | 60 |

**RAG vs MeMo** (`m-rag-vs-memo`, 22 questions about 5 MPs). MeMo answers from Qwen2.5-1.5B with a rank-64 LoRA adapter trained on 12,114 question–answer pairs that Haiku wrote from 1,269 speeches ("0xN"), or 24,537 when 955 distractor speeches by 284 other MPs are added ("1xN"). Opus may ask the memory model up to 8 questions; RAG uses the same Opus writer over BM25 hits, so the systems differ only in where the knowledge comes from.

| System | Correct or partly (of 22) | Claims a speech supports |
|---|---|---|
| MeMo 0xN / 1xN | 5 / 4 | 2% / 3% |
| RAG 0xN / 1xN | 11 / 10 | 82% / 75% |
| RAG 1xN, filtered to the MP (as the app) | 16 | 79% |

At this scale MeMo invents fluently: dates and quote-like detail, often the right MP and topic, but blended content, and it answered both questions that have no answer. Our MeMo is far smaller than the paper's, so this is a coursework-scale result, not a refutation; but 2–3% against 75–82% is far outside chance. Filtering to the MP matters most (16 against 10).

**Stance** (`c-stance`, 120 speeches, 8 per topic, labelled by Opus). Haiku zero-shot reaches macro-F1 0.818, zero-shot DeBERTa-v3-large NLI 0.523, and always answering "neutral" 0.154. Context drove most of the gains. Adding the date and party in power lifted Haiku from 0.79 to 0.85 against the labels of that version, because "this government failed" means a different party after 2009, 2017 and 2025. The live site then showed a 2025 NDC Finance Minister, blaming the previous government's debts, labelled as criticising the government; the model had not been told who was speaking. Adding the speaker and their party fixed that case (3 of 3 runs) and scored 0.818 against 0.807 for the earlier prompt on the same new reference. Most errors are between a side and neutral, rarely backing against criticising.

**Promise tracking** (`p-promises`, `p-promises-hansard`; 200 rows, labels person-checked). Haiku alone had a pledge precision of 0.55, and stricter prompts did not help; a Sonnet re-check of only what Haiku kept raised it to 0.875 (recall 0.78 within the candidates) for US$0.90. The keyword filter missed none of 50 real pledges in the sentences it dropped. Later speeches linked to the same pledge reached precision 0.89; their status label (done, in progress, not done, repeated) is right 80% of the time. The app holds 229 pledges from the corpus and 119 from the Daily Reports. **226 of the 229 are made on behalf of the government** by ministers; backbench MPs almost never pledge in the House. The live news check (`p-news`) found news for 18 of 20 pledges at US$0.07–0.13 each, after we fixed a silent failure in which 3 of 20 checks never searched. Topic assignment (`c-topics`) is weaker: bge-base names the question's topic for only 42.5% of speeches, so the topic chart is labelled as rough.

**Extensions by team members.**

**Voice questions (v-voice, 30 recorded questions).** The app can take a spoken question with the Whisper-small we fine-tuned on African-accented speech in Prosit 3 (M3). A team member recorded 30 questions, each naming a 9th Parliament MP or seat, two per region:

| Model | WER | Name exactly right | Topic words right |
|---|---|---|---|
| Zero-shot Whisper-small | 0.265 | 2 / 30 | 15 / 30 |
| Fine-tuned M3 (the app) | 0.228 | 4 / 30 | 18 / 30 |

M3 is a little better, but one speaker and 30 clips cannot show the gap is real. Ghanaian names fail ("Jaman North" became "German Nord", "Lawra" became "Laura"), as do Ghanaian words ("dumsor", "the falling cedi" became "the falling city"). So the MP comes from the place box, and the transcript fills an editable question box that waits for Search. On our 2-vCPU server a clip first took 16 s. Converting M3 to CTranslate2 int8 and running it with faster-whisper brought that to 7.0 s, at a small cost (WER 0.245, topic words right 16 of 30 against 18); the app now uses it (decision 0019).

**Twi (t-twi, 30 questions, 2 per topic).** A visitor can ask in Twi: the question is translated to English for the search, and the checked answer is translated back, so a dropped claim is never translated. The Twi questions were drafted with Google Translate and corrected by a native speaker. We counted how often the translated question finds the same top 3 speeches as the English one:

| Translator | Same top 3 | Top-3 overlap |
|---|---|---|
| None (Twi searched as typed) | 0.03 | 0.24 |
| Claude Haiku 5.5 | 0.27 | 0.48 |
| Claude Opus 5.5 (the app) | 0.60 | 0.78 |

GhanaNLP's Khaya refused every call (HTTP 401), so it is not measured. A native speaker rated all 60 Haiku and Opus answers 5 of 5 for meaning and fluency, so the ratings do not separate them; the second set of ratings was not independent. Both translators drift towards Akuapem forms although asked for Asante.

**A small stance model (c-distil, the same 120 speeches).** Haiku costs money for every speech, so we trained DeBERTa-v3-base on 1,980 speeches labelled by Haiku (US$0.22 of labels, US$2.21 of GPU). It reaches macro-F1 0.697 (three seeds: 0.699, 0.699, 0.693), below Haiku's 0.818 but well above zero-shot NLI (0.523), with no API cost and 0.66 s a speech on a CPU. It mostly reads the speech: the speech alone gives 0.677, everything but the speech 0.543. The app keeps Haiku; the small model is the offline fallback.

**Fairness audit (f-fairness, 8th and 9th Parliaments).** We added each MP's gender from Wikidata (9th Parliament: 41 women, 214 men, 23 unknown) and counted linked speeches per MP. In the 9th Parliament the median woman MP has 12 linked speeches against 20 for men, and the median NDC MP 11 against 42 for the NPP (28 of 187 NDC MPs have none). Most of this is how often MPs speak, not the linker: in the 9th it links 0.971 of women's speeches and 0.951 of men's. Linking was weakest in the north in the 8th Parliament (0.83 to 0.85, against 0.93 to 0.99 in most southern regions), and find-MP found only 6 of 20 Greater Accra places, all misses neighbourhood names. Only 3 test questions are about women MPs, too few to compare search quality.

> **To add (#84, all): user study.** 8 participants: SUS score, task success, and trust in the summary (`u-user-study`).

## 3.4 Cost and engineering

The project spent about US$41 of its US$100 Claude budget, under US$1 of Jev and about US$4 of GPU time on Modal, plus free Kaggle T4s. The public app is capped at US$2 a day. The code has 199 tests, 18 decision records and one change record per merged pull request saying who did the work and how AI was used. The corpus licence forbids redistribution, so the repository holds scripts and IDs, never corpus text.

## 3.5 Limits

- The test sets are small (13 to 120 items); differences under about 0.02 nDCG are noise.
- Most reference labels come from Opus, a model from the same company as most of our methods; the person checks cover samples, not every row.
- Speeches before August 2024 have no figures, because the corpus lost its digits.
- Place lookup is weakest on city neighbourhoods.
