# Results

Every saved result, one folder per run: predictions, `scores.json`, logs, and a `run.md` from [`TEMPLATE-run.md`](TEMPLATE-run.md). **A number in the report must come from here.** The table below is generated.

<!-- index -->

| Title | stage | owner | metric |
|---|---|---|---|
| [Smoke test of the app's new search (stemmed BM25 + MiniLM reranker)](a-app-reranker/run.md) | A | Joseph (run by Claude) | 1 real query returned 8 reranked speeches by the right MP in 1.6 s on a laptop CPU (first call); quality numbers are in r-retrieval |
| [The app on the real data, four journeys, driven headless](a-app-smoke/run.md) | A | Joseph Etse | 4/4 journeys ran with no error; data loads in about 5 s |
| [The app in the deck's Hansard-paper look, and its motion under reduced motion](a-app-theme/run.md) | A | Joseph Etse | motion on without a preference, off (drift hidden, no stamp, no ink-in) under reduced motion; 183 tests passed |
| [Topic chart card labels](a-chart-card/run.md) | A | Joseph | tooltip field names |
| [Place → MP lookup on 29 hand-labelled places (labels not yet checked)](a-find-mp/run.md) | A | Joseph Etse | right seat in the list 97%; exact list 79%; wrong-only 0 (29 places, unchecked labels) |
| [Place → MP lookup with a GeoNames town gazetteer](a-find-mp-gazetteer/run.md) | A | Joseph Etse | right seat in list 81.2% (was 64.6%); exact 52.1% (was 50%); 2 wrong-only (was 1) on 48 sourced places |
| [Place → MP lookup with old seat names (51 sourced renames and splits)](a-find-mp-old-names/run.md) | A | Joseph Etse | right seat in list 64.6% (was 62.5%); exact 50%; 1 wrong-only (48 sourced places) |
| [Place → MP lookup on 48 web-verified places (baseline before old names and neighbourhoods)](a-find-mp-verified/run.md) | A | Joseph Etse | right seat in list 62.5%; exact 50%; 1 wrong-only (48 places, sourced labels) |
| [Merging the 20 MPs who had two ids because of name word order](a-merge-mp-ids/run.md) | A | Joseph Etse | 943 → 923 people in common/mps.csv; 1,507 corpus speeches moved to the kept id; both utterance tables pass read_utterances |
| [Small stance model (DeBERTa-v3-base) trained on 1,980 Haiku labels](c-distil/run.md) | C | Eric Sunu (run by Claude) | macro-F1 vs Opus on the 120 test pairs: small model 0.697 (three seeds: 0.699, 0.699, 0.693), Haiku 0.818, party-only guess 0.529, zero-shot NLI 0.523; 0.66 s a speech on a CPU, no API; US$0.22 of labels and US$2.21 of Modal |
| [Zero-shot stance toward the government, Haiku vs DeBERTa NLI](c-stance/run.md) | C | Joseph (run by Claude) | macro-F1 vs Opus labels on 120 speeches, both told the date, the government, the speaker and their party (v3): Haiku 5.5 zero-shot 0.818, DeBERTa-v3-large zero-shot NLI 0.523 |
| [Zero-shot topics for every linked speech (bge-small vs bge-base), and the procedure margin](c-topics/run.md) | C | Joseph (run by Claude) | bge-base: right topic for 42.5% of 1,808 on-topic speeches (bge-small 27.5%); when it names a real topic it is right 60.4% of the time; 70% of all speeches go to procedure; margin tuned on odd questions raised recall-style accuracy to 56.5% on even ones but lowered precision to 0.54, so the app keeps margin 0 |
| [Corpus speaker → MP link coverage (2005–2024)](d-corpus-linking/run.md) | D | Joseph Etse | 83.0% of named-member speeches linked; 60/60 spot-checked links correct |
| [Daily Report PDFs, Sep 2024 – Nov 2026, parsed and linked to MPs](d-hansard/run.md) | D | Joseph Etse (parser by Claude) | 214 sittings → 56,135 speeches; 88.9% of named-member speeches linked to an MP, 275 MPs; 30/30 spot-checked links correct |
| [Cited answers from retrieved speeches (Claude Opus 5.5)](g-cited-answers/run.md) | G | Joseph Etse | 63/63 claims cite a retrieved speech; 58/63 (92%) supported by a Claude judge; 3/3 off-topic refused; US$0.58 |
| [Person check of the machine labels (links, cited claims, question pairs, promises)](j-jev-check/run.md) | D | Joseph Etse | links 97/97 right; claims 61 of 63 supported, 2 partly; relevance 0.86 agreement; promises pledge precision 0.875, link label accuracy 0.80 |
| [Claude API smoke test](llm-smoke-test/run.md) | G | Joseph Etse | 1 live call OK: claude-opus-5-5, 1.6 s, US$0.0017 |
| [MeMo subset and synthetic QA (Claude Haiku), ready for Kaggle training](m-memo/run.md) | M | Joseph Etse | 2,224 speeches (1,269 + 955 distractors), 24,537 QA pairs at 1xN / 12,114 at 0xN; pilot 44/45 pairs supported; US$5.31 |
| [RAG vs MeMo on the same 22 questions, with and without distractor speeches](m-rag-vs-memo/run.md) | M | Joseph Etse | claims a speech supports: MeMo 2/110 and 3/117, RAG 51/68 to 81/103; answers correct or partly correct: MeMo 5/22 and 4/22, RAG 10/22 to 16/22 (Opus judge) |
| [Live news check on 20 random pledges (cost, coverage, links)](p-news/run.md) | A | Joseph (run by Claude) | US$1.86 for 20 checks (US$0.07 to 0.13 each); v1: 3/20 never searched (fixed); v2: 18/20 found news, 56 items, 54/56 links not dead (42 open to a script, 12 block scripts or timed out, 2 return 404); relevance not yet read by a person |
| [Promise tracking, pledges and later mentions in Parliament](p-promises/run.md) | P | Joseph Etse | pledge precision 0.875, recall 0.78 within candidates; same-pledge link precision 0.89; person-checked labels (see j-jev-check) |
| [Promise tracking on the Daily Reports, Sep 2024 – Nov 2026](p-promises-hansard/run.md) | P | Joseph Etse (run by Claude) | 819 candidate sentences → 181 Haiku pledges → 119 confirmed by Sonnet, from 38 MPs; 114 later mentions for 58 of them; US$0.44 |
| [BM25 baseline search over the corpus table (speed and sample results)](r-bm25-baseline/run.md) | R | Joseph Etse | 326,637 speeches indexed in 21 s; median query 0.6 ms (quality not measured yet) |
| [The labelled question set (eval/questions.csv), machine-drafted](r-question-set/run.md) | R | Joseph Etse | 103 questions (93 with an answer, 10 with none), 26 MPs, 15/15 topics, 1,906 relevant speeches; Haiku vs Opus agree on 54/58 spot-checked verdicts; US$0.76 |
| [Retrieval compared on the question set (BM25, stemming, dense, hybrid, rerankers)](r-retrieval/run.md) | R | Joseph Etse | nDCG@10 BM25 0.426, BM25+stemming 0.446, hybrid bge-base 0.618, hybrid + MiniLM reranker 0.641, BM25+stemming + MiniLM reranker 0.597 (MP-filtered, 93 answered questions) |
| [Twi questions and answers - search agreement and native-speaker ratings of three translators](t-twi/run.md) | T | Alice Kara-Acquah | same top 3 / top-3 overlap (search): Opus 0.60 / 0.78, Haiku 0.27 / 0.48, no translation 0.03 / 0.24; ratings meaning / fluency: both 5.0 / 5.0 |
| [Voice questions - fine-tuned Whisper-small (Prosit 3, M3) against zero-shot Whisper-small on 30 recorded questions](v-voice/run.md) | V | Joseph Delali Kodzo Etse (taken over from Michael Boadi's #80) | WER M3 0.228 vs zero-shot 0.265; MP or seat name exactly right 4/30 vs 2/30; topic words right 18/30 vs 15/30; median 1.6 s a clip on a laptop CPU |
