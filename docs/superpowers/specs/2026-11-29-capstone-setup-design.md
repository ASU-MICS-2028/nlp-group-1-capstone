# Final project setup: "What Did My MP Say?"

- Date: 2026-11-29
- Status: Draft, waiting for approval

## Intent and the why

The ICS554 final project (Ashesi, Fall 2026) is a group NLP project of our choice. Faculty must approve it, and it must be technically compelling for a graduate class. Grading: problem identification 10%, literature review 15%, **solution and evaluation 50%**, ethical analysis 10%, writing 10% (a 4–7 page report with five required sections, the last being each member's contribution), and code organisation 5%. Code goes on GitHub, the report goes on Canvas, and the repo link sits on page 1 of the report. The course outline puts code submission and presentations in Week 13 (Nov 30 – Dec 4) and reports and the viva in Week 14 (Dec 7–11). **The team works to about two weeks (Joseph's call, 2026-11-29)**, so the full setup on days 1–2 is affordable. The outline's dates are treated as possibly out of date, as they were in Prosit 3. The instructor said the viva will test "lower-level understanding" of what each group built.

The project (proposed by Bernard, accepted by the group on 2026-11-28): **an app that tells any Ghanaian what their own MP has said in Parliament, on any topic, with proof.** The Hansard (Parliament's word-for-word record) is public but practically unread: thousands of PDFs, organised by date, not by MP or topic. Closing the gap between public and accessible is an NLP problem: entity resolution, retrieval, grounded summarisation and stance detection over a large, messy archive.

Input: a location (a constituency or town, with GPS as a bonus) plus a question ("What has my MP said about roads?"). Output: the MP (name, party, constituency, past MPs for the seat), a short summary of what they said with every claim linked to the exact speech and date, and their most-discussed topics and stance over time.

This document sets up **how the team works and how the parts fit together**. Model details belong to each slot owner.

## Goals

- A repo, `ASU-MICS-2028/nlp-group-1-capstone`, carrying over what worked in Prosit 3 (see "Lessons from Prosit 3").
- **Work split by pipeline stage** (the group's choice), with every interface between stages fixed and a **sample data file committed on day 1**, so all five people start building at once.
- One fixed test set and one scoring script per stage. Every number in the report comes from a saved file in `eval/results/`.
- Traceability as in Prosit 3: GitHub issues, decision records, a change record per PR saying who did what and how AI was used, and atomic notes for knowledge and learnings with generated indexes.
- A process light enough that all five people use it, not just the lead.

## Non-goals

- Model choices, hyperparameters and the LLM provider. Each owner decides these in their issue and records them as decisions.
- A public production deployment. The app runs locally or on a free host for the demo.
- Full coverage of every sitting since 2005 on day 1. Coverage grows as stage D runs.
- Rebuilding the knowledge folder. Relevant notes are copied from Prosit 3.
- **Promise tracking** (finding pledges in speeches and linking them to later mentions). It is parked as one issue labelled `future-work`, and no one touches it until the project is submitted and the semester is over (Joseph, 2026-11-30). It might be commercialised later; if so, note that the HF corpus is **NC** (non-commercial), so a commercial version would have to be rebuilt from the Hansard PDFs.

## Anti-goals (a failure even if it technically works)

- **A quote attributed to the wrong MP.** It harms a real person. Wrong links must surface as "unknown", never as a confident wrong name.
- **A summary claim that no cited speech supports.**
- A number in the report that is not in `eval/results/`.
- Code a member cannot explain without AI in the viva ("code is liability").
- The corpus, scraped PDFs, keys, `.env` files or personal details committed to the public repo.
- Four people waiting on one person's data pipeline (the Prosit 3 S0 problem).
- A process that only the lead uses (the Prosit 3 pattern).

## Constraints

- **Faculty approval is still needed** (the brief requires it). Joseph sends the one-paragraph pitch to Dr. Asamoah Owusu on day 1. Until it is approved, we build only things that would carry over to a changed scope.
- **Data:**
  - 2005 – Jul 2024: `MARIANNE-INRIA/PoliticalDebatesCorpus-EN` on Hugging Face, `africa.csv`, IDs starting `GhanaParliament_`. Not gated. Columns: `ID, date, speaker, text`. **Licence CC-BY-NC-ND 4.0**: fine for coursework, but the data is never committed (a download script only), and a public app serving derived summaries is a grey area for the ethics section. **Known defects seen in the first rows: digits are stripped ("born in Cape Coast on th September, .") and words run together ("mygreat privilege").** The `speaker` field has a name only, no party or constituency.
  - Aug 2024 – now: daily Hansard PDFs listed at `parliament.gh/docs?type=HS` (newest 18 Nov 2026). `robots.txt` disallows `/epanel/`, `/register9/`, `/infomax/` and `/onsite/`. The PDF links are relative (`pb/<date>.pdf`), resolved by page JavaScript, and the folder they are served from is not yet confirmed. If they sit under a disallowed path, we email the Hansard Department or download them by hand. The listing has duplicate entries.
  - MPs by Parliament (4th–9th): Wikipedia lists. Boundaries: Humanitarian Data Exchange (district level; constituency polygons may not exist).
- Python through `uv`. Few dependencies; each new one gets a decision record.
- GPU: Kaggle free T4s, as in Prosit 3 (decision 0012 there), for fine-tuning the stance model and for embedding the corpus. **No training or speed runs on members' laptops** without the owner agreeing first.
- LLM cost: if the generator uses a paid API, the owner states the expected cost in the issue before running the evaluation, and the spending ceiling goes in a decision record.
- Five members: Michael Boadi, Joseph Etse (lead), Alice Kara-Acquah, Bernard Marfo, Eric Sunu. Prosit 3 runs alongside, so time is shared.

## Lessons from Prosit 3

- **Only the lead used the process.** All 5 merged PRs were Joseph's. Ten days in, the other members had no merged work, and 11 of 17 issues were open. Separate plan files, change files and frontmatter on every note were too much for the others → the process is made cheaper here (see "Issues, PRs and records").
- **The shared first task blocked everyone for 6 days** (S0, mostly waiting on dataset approval) → here, the day-1 output is only a contract and a small sample file. The real data replaces the sample without code changes.
- **Kept because it worked:** a fixed test set and scorer per measurement, the `eval/results/<run>/` rule with logs as proof, the secrets pre-commit hook plus CI, `AGENTS.md` as the only instructions file, generated indexes, decision records, and owners editing only their own folders.
- **The knowledge folder is reused:** `rag`, `hallucination`, `sparse-vs-dense-retrieval`, `tf-idf`, `word-embeddings`, `evals-choose-models`, `encoder-only-vs-decoder-only`, `chunk-long-input`, `human-in-the-loop`, `cite-claims-not-general-knowledge`, `measure-before-adding-complexity`, `save-every-result-to-a-file`, `code-is-liability`, `ablation-study`, `alignment-3h`, `environment`, `team`, and the lecture/course sources. Prosit-specific ones (ASR, CTC, Whisper and so on) stay behind.

## Approaches considered (for splitting the work)

- **By pipeline stage, with day-1 sample files (chosen by the group).** One deep owner per stage, each owning one evaluation, which gives the report one results table per stage. The risk is a wrong data contract on day 1. It is softened by putting the contract in a decision record that all owners review on day 1.
- **By question type, end to end.** Good for the viva, but five people would each build their own retrieval and data handling.
- **Core team plus extras team.** Simpler to coordinate, but three people would keep getting in each other's way on one path.

## The design

### Owners

Bernard's original proposal (WhatsApp, 2026-11-28) listed four roles: A data, scraper, PDF → text and speaker parser; B retriever and RAG generator; C stance and topics; D app, location → MP and evaluation sets. Here B is split into R and G to make five slots, and each evaluation set goes to the stage it measures. On 2026-11-29 the group added a sixth piece of work, M: a RAG-vs-MeMo experiment, owned by Michael alongside R (Michael asked about QA-dataset fine-tuning instead of RAG; Joseph suggested MeMo). mem0 (a hosted/Apache-2.0 memory layer that remembers users across sessions) was considered and left out: it is not graded NLP work. Bernard takes stage D below, which matches his role A, with the same scope and the fallback chain from his plan (same-day lookup → MP list for that year → "unknown"). The other four slots were assigned by a shuffle (`random.Random(768765).shuffle`), recorded in decision 0002.

| Slot | Owner | Owns end to end | Evaluation it owns |
|---|---|---|---|
| D | Bernard | Corpus loader, Hansard scraper and PDF → text for Aug 2024 onward, speaker → MP linking (with "unknown" as a valid answer) | ~300 hand-checked utterances: share resolved at each fallback step, linking accuracy |
| R | Michael | Retrieval: BM25, dense embeddings, hybrid, reranker, filtered to one MP | ~100 labelled questions → Recall@k, nDCG@10, MRR; compare all variants |
| M | Michael | MeMo experiment ("Memory as a Model", Quek et al., arXiv 2605.15156, May 2026): synthetic QA pairs generated from a subset of speeches, a small memory model (e.g. Qwen2.5-1.5B or 3B with LoRA, on Kaggle) fine-tuned on them, and a frozen LLM that asks it sub-questions. Implemented from the paper (no public code). Bernard helps with the synthetic QA generation. Not part of the app | RAG (R + G) vs MeMo on the same subset and the same questions: answer accuracy, faithfulness, and whether each answer can be traced to a speech; robustness when other MPs' speeches are added as distractors |
| G | Alice | Answer writer: an LLM writes the summary using only retrieved speeches, with a citation on every claim | Faithfulness (is each claim supported by its cited speech?), citation accuracy, refusal when nothing relevant is found |
| C | Eric | Stance (support / oppose / neutral toward a topic) with fine-tuned DeBERTa vs zero-shot LLM; topic tracking over time (BERTopic) | ~500 hand-labelled (speech, topic) pairs → macro-F1 for each method; topic coherence and a qualitative check |
| A | Joseph | MP lists for each Parliament, location → constituency → MP (dropdown and town matching first, GPS as a bonus), the Streamlit app that joins every stage; plus the repo setup and day-1 contract (lead) | Town → constituency accuracy on a labelled list; an end-to-end check that the app answers the shared questions |

Report sections: each owner writes the Solution and Evaluation subsection for their stage. Problem identification, the literature review and the ethical analysis are shared, split by topic in one issue each. Joseph assembles the report.

### Day-1 contract (decision 0003) and sample files

Joseph writes these on day 1, and all owners review them before building:

- **`mps.csv`** (committed; public facts): `mp_id, name, name_variants, party, constituency, region, parliament, start_date, end_date`. Day 1 covers the current (9th) Parliament. Earlier Parliaments are added in slot A's issue.
- **Utterance table** (built by script into git-ignored `data/`; never committed): `utt_id, sitting_date, source (corpus | hansard_pdf), source_ref (corpus ID or PDF URL + page), speaker_raw, mp_id (null when unknown), link_method (exact | same_day | parliament_list | unknown), text`.
- **`samples/utterances_sample.csv`** (committed): about 200 utterances in exactly that format. Bernard writes it on day 1, linked by hand to `mps.csv`, so R, G, C and A can build at once. To keep the corpus licence, the sample text comes from **Hansard PDFs opened by hand in a browser** through the site's own viewer (3–5 recent sittings, public record). That needs no scraper and no answer about the PDF folder. Fallback if that fails on day 1: commit only `utt_id`s and a script that fills in the text from the HF corpus locally, keeping the same format. Recent PDFs keep digits and the corpus doesn't, so the sample is slightly cleaner than most of the real data. D's issue records this, and R, G and C re-check on the real data at the day-7 milestone.
- **Topics: one fixed shared list** in `common/topics.csv` (about 15, e.g. roads, health, education, energy, agriculture, security, economy and budget, jobs, water and sanitation, galamsey and environment), set on day 1 and reviewed by all owners. Everything that uses a topic uses this list: `eval/questions.csv`, the stance labels, `stance(text, topic)` and the app. BERTopic's discovered topics are mapped onto this list for display. Users still type free-text questions; the list is only for labelling, stance and the "most-discussed topics" view.
- **Function signatures**, one per stage, in `common/contracts.py` (only types and docstrings):
  - R: `search(query, mp_id=None, k=10) -> list[Hit(utt_id, score)]`
  - G: `answer(question, hits) -> Answer(summary, claims=[Claim(text, utt_ids)])`
  - C: `stance(text, topic) -> (label, probability)` and `topics(mp_id) -> list[(topic, count_by_year)]`
  - A: `find_mp(place) -> list[MP]`
- **Shared question set** `eval/questions.csv`: `qid, question, mp_id, topic, relevant_utt_ids`. Owned by R; also used by G and A.

Changing the contract needs a new decision record that supersedes 0003.

### Repo layout

```
README.md               what this is, results at a glance, how to run, folder guide, owners
AGENTS.md               rules for any coding assistant (CLAUDE.md, GEMINI.md, copilot point here)
common/contracts.py     day-1 interfaces (types only)
common/mps.csv          MP list (slot A maintains it after day 1)
samples/                day-1 sample files (committed, small)
data/                   built locally by scripts, git-ignored
pipeline/data/          D   (Bernard)
pipeline/retrieval/     R   (Michael)
pipeline/memo/          M   (Michael): RAG-vs-MeMo experiment
pipeline/answer/        G   (Alice)
pipeline/stance/        C   (Eric)
app/                    A   (Joseph): location → MP and the Streamlit app
eval/                   questions.csv, the labelled sets, one scorer per stage
eval/results/           every result: <run>/ with predictions, scores.json, run.md, logs
knowledge/              atomic notes + sources/ (copied subset from Prosit 3, plus papers for this project)
learnings/              one finding per file
docs/decisions/         ADRs
docs/changes/           one change record per PR (written from the PR's own text)
docs/meetings/          summaries only
report/                 report sections and figures
scripts/                check_secrets.py, build_indexes.py, download_corpus.py
.claude/skills/, .githooks/, .github/
```

Slides live in the shared Drive as a `.pptx` (team habit), with a link in the README.

### Issues, PRs and records (lighter than Prosit 3)

- **One issue per unit of work**, assigned to one person. **The plan goes in the issue body** (steps, alternatives to compare, failure cases, "done when"), from the issue form. No separate plan file.
- **One branch per issue**, merged by PR. The PR template asks for: what changed, who did it, how AI was used (which part, which tool, what the person checked), and links to decisions and learnings. The `finish-task` skill (or a CI step) copies that PR text into `docs/changes/<issue#>-<slug>.md`, so the change record exists without extra writing.
- **Decisions** keep the Prosit 3 format.
- **Atomic notes** keep frontmatter, but only `title` and `ai-use` are required.
- Indexes are generated by `scripts/build_indexes.py`. CI fails if one is stale.
- Skills carried over and adapted: `start-task` (fills the issue body), `new-decision`, `log-learning`, `finish-task`, `summarize-transcript`.

### First issues

1. Setup: scaffold, hook, CI, indexes, templates, skills, decisions 0001–0004 (Joseph, with Claude).
2. Knowledge: copy the Prosit 3 subset; add lectures 13–15 sources (Joseph).
3. Day-1 contract: `mps.csv` (9th Parliament), `common/contracts.py`, decision 0003 (Joseph); `samples/utterances_sample.csv` (Bernard).
4. Faculty approval email (Joseph).
5. D, R, M, G, C, A: one main issue per slot, plus one issue per labelled test set. M's first issue: a reading note on the MeMo paper (check its Table 2 directly) and a plan for the subset, model size and GPU cost before any run.
6. Report: problem identification, literature review, ethics: one issue each, split by topic across members; a member-contributions table generated from `docs/changes/`.
7. Slides and demo script.
8. Readings: one source note per key paper, spread across members (RAG, attribution and faithfulness evaluation, stance detection, parliamentary NLP, entity linking).
9. Future work (parked, label `future-work`, no assignee): promise tracking. The issue body records the idea from 2026-11-30 (pledge detection plus later-mention linking, showing evidence instead of verdicts, because an MP is not the government) and the licence note for any commercial use.

### Milestones

- **Day 1–2:** setup, contract and sample merged; approval email sent.
- **Day 4:** every stage runs on the sample; the app answers one question end to end.
- **Day 7:** full data in; every test set labelled.
- **Day 10:** every evaluation run and saved; report drafts in.
- **Day 12–14:** report, slides, viva prep.

Safety net: if the instructor holds the code to the Week 13 date after all, the day-4 version is submitted and later work improves it.

## Calls I made (correct any)

- **Plan in the issue body instead of a separate plan file, and change records copied from the PR.** This changes your Prosit 3 rule to fix the "only the lead used it" problem.
- **Sample text from our own PDF downloads, not the HF corpus,** because of the ND licence on a public repo.
- **Joseph owns the MP list and the contract**, as lead and slot A owner; Bernard owns the sample, since he links it.
- **Repo:** `ASU-MICS-2028/nlp-group-1-capstone` already exists (public, empty), and the local clone has `origin` set. Setup pushes the first commit there.
- **The report is joint** (the brief asks for "each team member's contribution", which implies one report).
- **The sample comes from PDFs opened by hand**, with an IDs-plus-script fallback, so day 1 never waits on scraping.
- **One fixed topic list (~15) shared by every stage**, so the labelled sets, stance and the app join up.
- **MeMo is an experiment, not an app feature.** The app answers with RAG because every claim must cite a speech. MeMo is compared against RAG on a subset with the same questions. Michael carries two pieces (R and M); if M runs late, R comes first because the app depends on it.
- **Left to the builder:** the `utt_id` scheme, whether `mp_id` is per person or per term, and how code switches from the sample to the real data.

## Left to the builder

- Exact frontmatter, index format, CI details and hook (reuse Prosit 3's).
- The wording of the issue form, PR template and skills.
- How the PR text becomes a change file (skill or CI).
- Which knowledge notes need edits after copying.
