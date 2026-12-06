# Results

Every saved result, one folder per run: predictions, `scores.json`, logs, and a `run.md` from [`TEMPLATE-run.md`](TEMPLATE-run.md). **A number in the report must come from here.** The table below is generated.

<!-- index -->

| Title | stage | owner | metric |
|---|---|---|---|
| [Corpus speaker → MP link coverage (2005–2024)](d-corpus-linking/run.md) | D | Joseph Etse | 83.0% of named-member speeches linked; 60/60 spot-checked links correct |
| [Claude API smoke test](llm-smoke-test/run.md) | G | Joseph Etse | 1 live call OK: claude-opus-5-5, 1.6 s, US$0.0017 |
| [BM25 baseline search over the corpus table (speed and sample results)](r-bm25-baseline/run.md) | R | Joseph Etse | 326,637 speeches indexed in 21 s; median query 0.6 ms (quality not measured yet) |
