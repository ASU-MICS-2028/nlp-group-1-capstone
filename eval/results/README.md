# Results

Every saved result, one folder per run: predictions, `scores.json`, logs, and a `run.md` from [`TEMPLATE-run.md`](TEMPLATE-run.md). **A number in the report must come from here.** The table below is generated.

<!-- index -->

| Title | stage | owner | metric |
|---|---|---|---|
| [The app on the real data, four journeys, driven headless](a-app-smoke/run.md) | A | Joseph Etse | 4/4 journeys ran with no error; data loads in about 5 s |
| [Place → MP lookup on 29 hand-labelled places (labels not yet checked)](a-find-mp/run.md) | A | Joseph Etse | right seat in the list 97%; exact list 79%; wrong-only 0 (29 places, unchecked labels) |
| [Place → MP lookup with a GeoNames town gazetteer](a-find-mp-gazetteer/run.md) | A | Joseph Etse | right seat in list 81.2% (was 64.6%); exact 52.1% (was 50%); 2 wrong-only (was 1) on 48 sourced places |
| [Place → MP lookup with old seat names (51 sourced renames and splits)](a-find-mp-old-names/run.md) | A | Joseph Etse | right seat in list 64.6% (was 62.5%); exact 50%; 1 wrong-only (48 sourced places) |
| [Place → MP lookup on 48 web-verified places (baseline before old names and neighbourhoods)](a-find-mp-verified/run.md) | A | Joseph Etse | right seat in list 62.5%; exact 50%; 1 wrong-only (48 places, sourced labels) |
| [Corpus speaker → MP link coverage (2005–2024)](d-corpus-linking/run.md) | D | Joseph Etse | 83.0% of named-member speeches linked; 60/60 spot-checked links correct |
| [Cited answers from retrieved speeches (Claude Opus 5.5)](g-cited-answers/run.md) | G | Joseph Etse | 63/63 claims cite a retrieved speech; 58/63 (92%) supported by a Claude judge; 3/3 off-topic refused; US$0.58 |
| [Claude API smoke test](llm-smoke-test/run.md) | G | Joseph Etse | 1 live call OK: claude-opus-5-5, 1.6 s, US$0.0017 |
| [Promise tracking, pledges and later mentions in Parliament](p-promises/run.md) | P | Joseph Etse | pledge precision 0.75, recall 0.86 within candidates; same-pledge link precision 0.78; labels by Opus, not yet checked by a person |
| [BM25 baseline search over the corpus table (speed and sample results)](r-bm25-baseline/run.md) | R | Joseph Etse | 326,637 speeches indexed in 21 s; median query 0.6 ms (quality not measured yet) |
| [The labelled question set (eval/questions.csv), machine-drafted](r-question-set/run.md) | R | Joseph Etse | 103 questions (93 with an answer, 10 with none), 26 MPs, 15/15 topics, 1,906 relevant speeches; Haiku vs Opus agree on 54/58 spot-checked verdicts; US$0.76 |
| [Retrieval compared on the question set (BM25, stemming, dense, hybrid, rerankers)](r-retrieval/run.md) | R | Joseph Etse | nDCG@10 BM25 0.426, BM25+stemming 0.446, hybrid bge-base 0.618, hybrid + MiniLM reranker 0.641, BM25+stemming + MiniLM reranker 0.597 (MP-filtered, 93 answered questions) |
