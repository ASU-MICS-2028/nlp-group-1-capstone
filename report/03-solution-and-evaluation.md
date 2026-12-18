# 3. Solution and Evaluation

Every number comes from a saved, re-runnable run; its folder under `eval/results/` is named in brackets, with the command, data, settings and cost.

## 3.1 What we built

*What Did My MP Say?* is a live web app (https://34-38-179-68.sslip.io). A visitor types a place and a question in everyday words. The pipeline:

1. **Data.** The Ghanaian rows of the PoliticalDebatesCorpus (CC BY-NC-ND 4.0): 346,173 speeches from 1,583 sittings, 2005 to July 2024, whose PDF extraction lost all digits. For September 2024 to November 2026 we wrote our own parser for Parliament's 214 Daily Report PDFs, which keeps the numbers: 56,135 speeches (`d-hansard`).
2. **Speaker → MP linking.** A printed name ("Mr Iddrisu") is matched to the MP lists of the 4th to 9th Parliaments, and linked only when exactly one MP fits.
3. **Place → MP.** A town goes to its constituency through seat names, old seat names and a GeoNames town gazetteer.
4. **Retrieval.** Stemmed BM25 over that MP's speeches (top 50), reranked by a MiniLM cross-encoder on the server's CPU.
5. **Cited answers, checked.** Claude Opus 5.5 writes a short answer under a JSON schema; every claim must cite one of the retrieved speeches, or it is dropped. Then TypeSafe's Jev, from another company, checks each claim against its speech: unbacked claims are removed, and one that adds a detail is marked "partly" (decision 0017).
6. **Stance and topics.** Haiku 5.5 labels each speech shown as backing, criticising or taking no side on the government's handling of the question, told the date, the party in power, the speaker and the speaker's party. A bge-base embedding sorts speeches into 15 topics for a per-MP chart.
7. **Promise tracking.** Haiku picks concrete pledges from commitment-like sentences and Sonnet 5.5 re-checks them; BM25 finds later speeches about each pledge; Opus with web search checks the news on request. The page shows evidence only, never a verdict.

We also ran a research comparison the app does not use: RAG against MeMo (Section 3.3).

## 3.2 How we evaluated

Each stage has its own test set. Where labels came from a model we say so; for the answer check, two models from different companies (Claude and Jev) labelled every row and a team member decided all 55 disagreements (`j-jev-check`).

The retrieval test set (`r-question-set`) has **103 questions** about 26 MPs, covering all 15 topics in voters' wording ("What has she said about road accidents?"); ten have no answer in the record. To avoid favouring BM25, each candidate pool combined BM25's top 30, a keyword scan and 15 random speeches. Haiku judged all 6,387 candidates (a person agreed on 43 of 50).

## 3.3 Results

**Linking** (`d-corpus-linking`, `d-hansard`, `d-link-check`; write-up in `j-jev-check`). 83.0% of named-member speeches in the corpus and 88.9% in the Daily Reports link to an MP; all 97 judgeable links in a random 100 name the right MP.

**Place → MP** (`a-find-mp-gazetteer`, 48 places with sourced labels). The right seat is in the list for 81.2% of places, up from 62.5% with seat names alone; the list is exactly right for 52.1%, because old Accra and Kumasi neighbourhoods return every seat of the old district.

**Retrieval** (`r-retrieval`, 93 answerable questions, every search filtered to the MP as in the app):

| Method | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 | 0.426 | 0.210 |
| BM25 + stemming | 0.446 | 0.227 |
| Dense bge-base | 0.558 | 0.299 |
| Hybrid: BM25 + bge-base, reciprocal rank fusion | 0.618 | 0.328 |
| **BM25 + stemming → MiniLM reranker (the app)** | **0.597** | 0.314 |
| Hybrid → MiniLM reranker | 0.641 | 0.346 |

The reranker beats stemmed BM25 on 71 questions and loses on 16 (sign test, p = 2×10⁻⁹). Hybrid with the reranker is best (p = 0.0009) but needs a 0.5–1 GB vector index on what was then a 4 GB server (8 GB since decision 0015), so the app reranks stemmed BM25 (decision 0012). 

**Cited answers** (`g-cited-answers`, `j-jev-check`, 13 questions). All 63 claims cite a speech the writer was given; a person judged 61 of 63 supported and 2 partly supported. All 3 off-topic questions were refused. The live Jev check dropped none of the 63 claims against their own speeches, 62 against speeches from other questions and 60 against other speeches on the same question.

**RAG vs MeMo** (`m-rag-vs-memo`, 22 questions about 5 MPs). MeMo answers from Qwen2.5-1.5B with a LoRA adapter trained on 12,114 question–answer pairs Haiku wrote from 1,269 speeches ("0xN"), or 24,537 with distractor speeches by other MPs ("1xN").

| System | Correct or partly (of 22) | Claims a speech supports |
|---|---|---|
| MeMo 0xN / 1xN | 5 / 4 | 2% / 3% |
| RAG 0xN / 1xN | 11 / 10 | 82% / 75% |
| RAG 1xN, MP only (the app) | 16 | 79% |

At this scale MeMo invents fluently and answered both questions that have no answer; ours is far smaller than the paper's, so this is not a refutation.

**Stance** (`c-stance`, 120 speeches, 8 per topic, labelled by Opus). Haiku zero-shot reaches macro-F1 0.818 and zero-shot DeBERTa-v3-large NLI 0.523. Context drove most of the gains: adding the date and party in power lifted Haiku from 0.79 to 0.85 (each against its own Opus labels), because "this government failed" means a different party after 2009, 2017 and 2025. Adding the speaker and their party fixed a live error (section 4.2); on Opus labels made with that prompt, Haiku scores 0.818, against 0.807 without it.

**Promise tracking** (`p-promises`, `p-promises-hansard`; 200 rows, labels person-checked). Against Opus's labels, Haiku alone had a pledge precision of 0.54 and a Sonnet re-check raised it to 0.75; on the person-checked labels it is 0.875 (recall 0.78 within the candidates). Later speeches linked to a pledge reached precision 0.89, their status label right 80% of the time. The app holds 229 pledges from the corpus and 119 from the Daily Reports. **226 of the 229 are made on behalf of the government** by ministers; backbench MPs almost never pledge in the House. Topics (`c-topics`) are weaker: bge-base names the question's topic for 42.5% of speeches, so the chart is labelled rough.

**Voice questions (v-voice, 30 recorded questions).** On 30 spoken questions Joseph recorded, our Prosit 3 Whisper-small fine-tuned on African-accented speech (M3) had, against zero-shot Whisper-small, a WER of 0.228 against 0.265, MP or seat name right in 4 of 30 clips against 2, topic words in 18 against 15; one speaker and 30 clips cannot show the gap is real. Ghanaian names fail ("Jaman North" became "German Nord"), so the MP comes from the place box and the transcript fills an editable question box. Running M3 in CTranslate2 int8 with faster-whisper cut a clip on our 2-vCPU server from 16 s to 7.0 s (WER 0.245); the app uses it (decision 0019).

**Twi (t-twi, 30 questions, 2 per topic).** On Twi questions drafted with Google Translate and corrected by a native speaker, we counted how often the translation finds the same top 3 speeches as the English question:

| Translator | Same top 3 | Top-3 overlap |
|---|---|---|
| None (Twi searched as typed) | 0.03 | 0.24 |
| Claude Haiku 5.5 | 0.27 | 0.48 |
| Claude Opus 5.5 (the app) | 0.60 | 0.78 |

Two dedicated translators do worse: GhanaNLP's Khaya gets 0.30 and Meta's open NLLB-200 0.40 (600M; 0.37 at 3.3B). Both lose the local word the search needs ("dumsor" became "the drummer" in Khaya, "galamsey" became "pollution" in NLLB). This tests only turning a short question into search words. A native speaker rated all 60 Haiku and Opus answers 5 of 5, so ratings do not separate them.

**A small stance model (c-distil, the same 120 speeches).** We trained DeBERTa-v3-base on 1,980 speeches labelled by Haiku. It reaches macro-F1 0.697, below Haiku's 0.818 but well above zero-shot NLI (0.523), with no API cost; the speech alone gives 0.677. The app keeps Haiku; the small model could serve as an offline fallback but is not wired in.

**Fairness audit (f-fairness, 8th and 9th Parliaments).** We added each MP's gender from Wikidata (9th Parliament: 41 women, 214 men, 23 unknown) and counted linked speeches per MP. In the 9th Parliament the median woman MP has 12 linked speeches against 20 for men, and the median NDC MP 11 against 42 for the NPP. Most of this is how often MPs speak, not the linker, which links 0.971 of women's speeches and 0.951 of men's. Linking was weakest in the north in the 8th Parliament (0.83 to 0.85).

**User study (`u-user-study`).** Six people (five forms; two answered together) used the live site on 18 December; the other two planned sessions were not run. All five forms found the MP and an answer, mostly within two minutes (two needed help finding the MP, one finding the answer). The System Usability Scale (Brooke, 1996) averaged 76 (82.5 without one participant who agreed with every statement). Trust was high: "I trust the summary" averaged 4.4 of 5. But three of five could not tell whether the opened speech backed the summary, nobody noticed the AI-check line without being shown it, and only one could explain the stance dot, with help and wrongly. People trusted the summary more than they checked it (section 4.5). We have since made the dot legend and the check line into visible boxes (#135), not yet retested.

## 3.4 Cost and engineering

The project spent about US$43 of its US$100 Claude budget, under US$1 of Jev and about US$7 of GPU time on Modal. The code has 209 tests, 19 decision records and a change record for each piece of work saying who did the work and how AI was used.

## 3.5 Limits

- The test sets are small (13 to 120 items); differences under about 0.02 nDCG are noise.
- Most reference labels come from Opus, a model from the same company as most of our methods; the person checks cover samples, not every row.
- Speeches before August 2024 have no figures, because the corpus lost its digits.
- Place lookup is weakest on city neighbourhoods.
- Speakers who share a surname stay unlinked; weighing constituency, date and party together (Fellegi & Sunter, 1969) could link more.
- The user study had six people, mostly aged 18 to 25, recruited by the team.
