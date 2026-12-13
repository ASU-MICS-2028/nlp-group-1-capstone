---
title: Merging the 20 MPs who had two ids because of name word order
stage: A
owner: Joseph Etse
metric: "943 → 923 people in common/mps.csv; 1,507 corpus speeches moved to the kept id; both utterance tables pass read_utterances"
---

# Merging the 20 MPs who had two ids because of name word order

- **Issue:** #103
- **Command:** `uv run python scripts/build_mps.py`, then `uv run python scripts/merge_mp_ids.py`, `uv run python -m pipeline.stance.topics --counts data/topics`, `uv run python -m pipeline.retrieval.bm25`
- **Data:** the six Wikipedia pages fetched again on 13 Dec 2026; `data/utterances_corpus.csv` (built 5 Dec) and `data/utterances_hansard.csv` (built 10 Dec)
- **Settings:** topic margin 0 (the app's setting, c-topics); stemmed BM25 (decision 0012)
- **Files:** `merge.log` (counts and the read_utterances check), `check.txt` (four merged MPs: first year on the seat and speech count)
- **Cost:** none (about a minute on the laptop)

**Result:** the rebuilt `mps.csv` differs from the old one only in `mp_id`, on 23 rows: 20 ids are gone and 943 people become 923. Every pair was checked by hand: same seat, same party, terms that follow on (Bayon, Jabaah and Ussif left the seat for a term and came back for the same party). 1,507 corpus speeches and 0 Daily Report speeches moved to the kept id, plus 17 rows in two intermediate promise files. Haruna Iddrisu now has 5,213 speeches (5,211 + 2) and has been the MP since 2005; Alfred Kwame Agbesi 1,866 (1,590 + 276); Mohammed Mubarak Muntaka 1,094 (734 + 360). Topic counts total 50,795 before and after.

**Limits:** only same-seat pairs whose name words match exactly are merged. A name spelled differently (not just reordered) still gives two ids. The kept id is the newest Parliament's word order, so `muntaka-mohammed-mubarak` (used in `eval/results/m-memo/`, a finished run) is now `mubarak-mohammed-muntaka`. `data/index/bm25_stem/` (an older experiment index used only by `pipeline/retrieval/dense_kaggle.py`) was not rebuilt.
