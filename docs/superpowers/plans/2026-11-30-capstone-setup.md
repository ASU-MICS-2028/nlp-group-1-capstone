# Final Project Setup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the empty `ASU-MICS-2028/nlp-group-1-capstone` repo into a working team repo (guards, generated indexes, lighter workflow, knowledge, decisions, GitHub issues) plus the day-1 data contract, so all five members can start their stage at once.

**Architecture:** Port the Prosit 3 scaffold (`/Users/josetseph/Projects/Technical/ashesi/p3-m3`, read-only reference) with three changes: plans live in the issue body (no `docs/plans/`), change records are generated from the PR text by `scripts/pr_to_change.py`, and only `title` and `ai-use` are required in frontmatter. The day-1 contract is `common/contracts.py` (types plus CSV loaders that validate), `common/mps.csv`, `common/topics.csv` and an empty `eval/questions.csv`. Three PRs: #1 setup, #2 knowledge, #3 contract.

**Tech Stack:** Python ≥3.12 through `uv`; pytest; pandas + lxml (for the MP list; everyone will need pandas); `gh` CLI; GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-29-capstone-setup-design.md`

## Global Constraints

- The repo is **public**. Never commit: `.env`, keys, `data/`, the HF corpus (`africa.csv` or any part of it), Hansard PDFs, model weights, audio.
- Python through `uv` (`uv sync`, `uv add`, `uv run`). Day-1 dependencies: `pandas`, `lxml`; dev: `pytest`. Any other dependency needs a decision record.
- No training or speed runs on a member's laptop.
- Index files (`README.md` in each indexed folder) are generated below the `<!-- index -->` line; never hand-edited there.
- Owners: D Bernard (`adjeibernardmarfo`), R + M Michael (`1realMicheal`), G Alice (`thealiceiris`), C Eric (`ElikplimSunu`), A Joseph (`josetseph`, also lead and setup).
- Shuffle record for decision 0002: `random.Random(768765).shuffle(["Joseph Etse","Alice Kara-Acquah","Michael Boadi","Eric Sunu"])` against slots `[R, G, C, A]` gave R Michael, G Alice, C Eric, A Joseph. M went to Michael by group choice on 2026-11-29.
- Prose in every file: plain words, short sentences (team style, as in Prosit 3).
- Commits end with the session's attribution lines, if any.

## Review Focus

1. **A Hansard PDF or the corpus CSV staged by accident** → the commit is blocked with a clear message (test in Task 2).
2. **A note, decision or change file without `ai-use`** → the index build fails and names the file (test in Task 3).
3. **A PR whose body leaves the AI-use section empty or as the template comment** → `pr_to_change.py` refuses and writes nothing (test in Task 4).
4. **An utterance row where `mp_id` and `link_method` disagree** (an id with `unknown`, or no id with `exact`) → `read_utterances` raises with the row number. A wrong link is the project's worst failure (test in Task 9).
5. **Ghanaian MP names with titles, hyphens and initials** ("Hon. Dr. Francis Kwaku Owusu-Adjapong") and **two MPs with the same name** → clean variants and unique ids (tests in Task 10).

---

### Task 1: Initial commit, labels and issues

**Files:**
- Create: `README.md` (stub: one line title + "Setup in progress, see issue #1"), `.gitignore` (Prosit 3's, minus `checkpoints/` and `wandb/`, plus `*.pdf` and `!report/**/*.pdf`)
- Already exists (uncommitted): `docs/superpowers/specs/2026-11-29-capstone-setup-design.md`, this plan

**Interfaces:**
- Produces: issue numbers #1 setup, #2 knowledge, #3 day-1 contract. Later tasks and change files refer to these numbers.

- [ ] **Step 1:** In `/Users/josetseph/Projects/Technical/ashesi/nlp-group-1-capstone`, write the two files, then `git add README.md .gitignore docs/superpowers && git commit -m "Start the repo: design doc and setup plan" && git push -u origin main`. Expected: `main` exists on GitHub.
- [ ] **Step 2: Labels.** `gh label create <name> --color <hex>` for: `setup`, `D`, `R`, `M`, `G`, `C`, `A`, `knowledge`, `report`, `slides`, `reading`, `eval-set`, `future-work`.
- [ ] **Step 3: Issues, in this order so the numbers hold** (`gh issue create --title … --body … --label … --assignee …`). Each body has the sections `Goal`, `Plan` (steps, alternatives, failure cases; "to be filled by start-task" when not yet planned), `Blocked by`, `Done when` (checklist):
  1. Repo setup: guards, indexes, workflow, skills, decisions 0001–0006 (josetseph, `setup`)
  2. Knowledge: Prosit 3 subset, final project brief, lectures 13–14 (josetseph, `knowledge`)
  3. Day-1 contract: contracts.py, mps.csv (9th Parliament), topics.csv, questions.csv (josetseph, `setup`)
  4. Faculty approval message sent and answer recorded (josetseph, `setup`)
  5. D: day-1 sample of ~200 linked utterances from 3–5 Hansard PDFs (adjeibernardmarfo, `D`; blocked by #3)
  6. D: corpus loader, Hansard scraper, PDF → text, speaker → MP linking (adjeibernardmarfo, `D`)
  7. D eval set: ~300 hand-checked utterance links (adjeibernardmarfo, `D`, `eval-set`)
  8. R: retrieval: BM25, dense, hybrid, reranker (1realMicheal, `R`)
  9. R eval set: ~100 labelled questions in eval/questions.csv (1realMicheal, `R`, `eval-set`)
  10. M: MeMo reading note (check Table 2) and plan: subset, model size, GPU cost (1realMicheal, `M`, `reading`)
  11. M: RAG vs MeMo experiment (1realMicheal, `M`; blocked by #10)
  12. G: cited RAG answer writer (thealiceiris, `G`)
  13. G eval: faithfulness and citation accuracy (thealiceiris, `G`, `eval-set`)
  14. C: stance, fine-tuned DeBERTa vs zero-shot LLM (ElikplimSunu, `C`)
  15. C eval set: ~500 labelled (speech, topic) pairs (ElikplimSunu, `C`, `eval-set`)
  16. C: topic tracking over time (BERTopic mapped to topics.csv) (ElikplimSunu, `C`)
  17. A: MP lists for the 4th–8th Parliaments (josetseph, `A`)
  18. A: location → constituency → MP, and its eval list (josetseph, `A`)
  19. A: Streamlit app joining every stage (josetseph, `A`)
  20. Report: problem identification (unassigned, `report`)
  21. Report: literature review (unassigned, `report`)
  22. Report: ethical analysis (unassigned, `report`)
  23. Report assembly and member-contributions table (josetseph, `report`)
  24. Slides and demo script (unassigned, `slides`)
  25. Future work: promise tracking. **Do not touch until the project is submitted and the semester is over.** (no assignee, `future-work`). Body: pledge detection plus later-mention linking; show evidence, never "kept/broken" verdicts, because an MP is not the government; the HF corpus is NC, so a commercial version must be rebuilt from Hansard PDFs.

  Expected: `gh issue list --limit 30` shows #1–#25 with these titles. If a number is off (e.g. an issue already existed), stop and report it, because later tasks cite #1–#3.
- [ ] **Step 4:** `git switch -c 1-repo-setup`. Tasks 2–7 commit on this branch.

### Task 2: Secret and data guard

**Files:**
- Create: `scripts/check_secrets.py` (from p3-m3), `.githooks/pre-commit` (from p3-m3, unchanged), `tests/test_check_secrets.py` (from p3-m3, plus the tests below), `pyproject.toml`

**Interfaces:**
- Produces: `python3 scripts/check_secrets.py --staged | --all`, exit status non-zero with a "Blocked, the repo is public" message.

- [ ] **Step 1:** Write `pyproject.toml`: `name = "nlp-group-1-capstone"`, `requires-python = ">=3.12"`, dependencies `pandas`, `lxml`, dev group `pytest`, `[tool.pytest.ini_options] pythonpath = ["."]`, plus a `network` marker skipped by default (as in p3-m3). Run `uv sync`.
- [ ] **Step 2: Failing tests** in `tests/test_check_secrets.py` (reuse p3-m3's temp-repo fixture):
  - `test_blocks_hansard_pdf`: staging `hansard/18th November, 2026.pdf` → exit ≠ 0, output contains that path.
  - `test_allows_report_pdf`: staging `report/final.pdf` (small) → exit 0.
  - `test_blocks_corpus_csv`: staging `scratch/africa.csv` → exit ≠ 0.
  - `test_allows_sample_csv`: staging a 2 KB `samples/utterances_sample.csv` → exit 0.
- [ ] **Step 3:** Run `uv run pytest tests/test_check_secrets.py -q`. Expected: the 4 new tests FAIL.
- [ ] **Step 4:** In `BAD_PATH`, add `(^|/)africa\.csv$` and `\.pdf$`, with an exception for paths starting `report/` (check it before the pattern, in `main`). Update the blocked message to "secrets, data, a model, audio or a PDF".
- [ ] **Step 5:** Run the tests. Expected: all pass. `chmod +x .githooks/pre-commit && git config core.hooksPath .githooks`.
- [ ] **Step 6:** Commit: `Secret and data guard: blocks .env, keys, data, corpus, PDFs, models, audio`.

### Task 3: Generated indexes

**Files:**
- Create: `scripts/build_indexes.py` (from p3-m3), `tests/test_build_indexes.py` (from p3-m3, adapted), `README.md` with a `<!-- index -->` line in each of: `knowledge/`, `knowledge/sources/`, `learnings/`, `docs/decisions/`, `docs/changes/`, `eval/results/`

**Interfaces:**
- Produces: `python3 scripts/build_indexes.py [--check]`; `read_frontmatter(path: Path, required: tuple[str, ...] = ("title", "ai-use")) -> dict[str, str]`.

- [ ] **Step 1: Failing tests:**
  - `test_missing_ai_use_fails`: a `learnings/x.md` with `title` but no `ai-use` → `main(["--root", tmp])` returns 1, and stderr names `learnings/x.md` and `ai-use`.
  - `test_results_need_only_title`: `eval/results/r1/run.md` with `title, stage, owner, metric` and no `ai-use` → returns 0, and the index row shows the `stage` and `metric` values.
  - `test_no_plans_folder`: the generated set of index paths does not include `docs/plans/README.md`.
  - Keep p3-m3's stale-check, duplicate-decision-number and pipe-escaping tests.
- [ ] **Step 2:** Run them. Expected: the new ones FAIL.
- [ ] **Step 3:** Change `FOLDERS` to: `knowledge (*.md: tags, author)`, `knowledge/sources (*.md: source)`, `learnings (*.md: tags, author)`, `docs/decisions ([0-9]*.md: status, date)`, `docs/changes (*.md: owner, issue, ai-use)`, `eval/results (*/run.md: stage, owner, metric)`. Add the `required` parameter. `eval/results` passes `("title",)`; every other folder uses the default.
- [ ] **Step 4:** Write each folder's `README.md`: one or two plain sentences on what goes there and which template to use, then `<!-- index -->`. Run `python3 scripts/build_indexes.py` and then the tests. Expected: all pass.
- [ ] **Step 5:** Commit: `Generated indexes; ai-use required on every note`.

### Task 4: Change records from the PR text

**Files:**
- Create: `scripts/pr_to_change.py`, `tests/test_pr_to_change.py`, `.github/pull_request_template.md`, `docs/changes/TEMPLATE.md` (kept as the reference shape)

**Interfaces:**
- Consumes: `gh pr view <N> --json number,title,body,headRefName`.
- Produces: `change_file(pr: dict) -> tuple[str, str]` returning `(filename, content)`, where the filename is `<headRefName>.md` (branches are `<issue#>-<slug>`). CLI: `python3 scripts/pr_to_change.py <PR#>` writes `docs/changes/<filename>` and runs nothing else.

The PR template (exact headings, which the parser relies on):

```markdown
Closes #

## What changed
<!-- Plain words: what someone using the repo can now do. Name the main files. -->

## Who did it
<!-- Your name. Others who helped, and with what. -->

## AI use
<!-- First line: one-line summary (it becomes the index entry). Then:
- What AI did (which parts, which tool):
- What I did myself:
- How I checked the AI's part: -->

## Produced
<!-- Links to learnings/, docs/decisions/, eval/results/. "none" is fine. -->

## Checklist
- [ ] Every reported number is saved in `eval/results/`
- [ ] `python3 scripts/build_indexes.py` was run
- [ ] I can explain every line of this PR without AI (viva)
```

- [ ] **Step 1: Failing tests:**
  - `test_builds_change_file`: a PR dict with title "Retrieval: BM25 baseline", branch `8-bm25`, body `Closes #8` plus filled sections ("Michael Boadi", AI-use first line "Claude wrote the BM25 wrapper; Michael checked it on 10 queries") → filename `8-bm25.md`. The content's frontmatter has `title: Retrieval: BM25 baseline`, `owner: Michael Boadi`, `issue: "#8"`, `pr: "#<number>"`, and `ai-use: Claude wrote the BM25 wrapper; Michael checked it on 10 queries`. The body keeps the What changed, AI use and Produced sections.
  - `test_refuses_empty_ai_use`: AI use section containing only the template comment → raises `ValueError` mentioning "AI use".
  - `test_refuses_missing_closes`: no `Closes #N` → `ValueError`.
  - `test_cli_writes_nothing_on_error`: `main` with a mocked `gh` returning the empty-AI-use PR → exit 1, and no file in `docs/changes/`.
- [ ] **Step 2:** Run them. Expected: FAIL (module missing).
- [ ] **Step 3:** Implement `change_file`. Strip `<!-- … -->` comments, split on `^## ` headings, and require non-empty `What changed`, `Who did it` and `AI use`. `owner` is the first line of Who did it, and `ai-use` is the first line of AI use (stripped of a leading `- `). Implement `main(argv)`, which shells out to `gh` with `subprocess.run(..., check=True)`.
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Commit: `Change records generated from the PR text`.

### Task 5: Workflow files, CI and skills

**Files:**
- Create: `.github/ISSUE_TEMPLATE/task.yml`, `.github/workflows/checks.yml` (from p3-m3, unchanged), `docs/decisions/TEMPLATE.md`, `knowledge/TEMPLATE.md`, `learnings/TEMPLATE.md` (from p3-m3; replace AfriSpeech examples with Hansard ones), `eval/results/TEMPLATE-run.md` (frontmatter `title, stage, owner, metric`), `docs/meetings/README.md` (from p3-m3), `.claude/skills/{start-task,new-decision,log-learning,finish-task,summarize-transcript}/SKILL.md`, `.claude/settings.json`, `.env.example`

**Interfaces:**
- Consumes: Task 4's PR template headings and `scripts/pr_to_change.py`.

- [ ] **Step 1: Issue form.** p3-m3's `task.yml`, with slot options `[setup, D, R, M, G, C, A, knowledge, report, slides, reading, eval-set]`, the "Plan file" field replaced by a **Plan** textarea (steps, alternatives to compare, failure cases, expected GPU/API cost), and Blocked by and Done when kept.
- [ ] **Step 2: Skills**, adapted from p3-m3:
  - `start-task`: step 5 writes the plan into the issue body (`gh issue view N --json body`, add the Plan section, then `gh issue edit N --body-file`) instead of a plan file. It reads `knowledge/sources/final-project-brief.md`. Alternatives are measured with that stage's scorer in `eval/`.
  - `finish-task`: step 3 becomes "open the PR with the template filled in with your member (ask who did what and how AI was used; never guess), then run `python3 scripts/pr_to_change.py <PR#>`, commit the file to the branch and push". There is no plan status to mark.
  - `log-learning`: the fair-comparison rule points at the stage's test set in `eval/`.
  - `new-decision`: unchanged.
  - `summarize-transcript`: "relevance to Prosit 3" becomes "relevance to the final project".
- [ ] **Step 3:** `settings.json` from p3-m3, with `Bash(uv run python -m common.*)` replaced by `Bash(uv run python -m pipeline.*)`, `Bash(uv run python -m app.*)` and `Bash(python3 scripts/pr_to_change.py*)`. `.env.example`: `HF_TOKEN=`, `KAGGLE_USERNAME=`, `LLM_API_KEY=` (the name is final once G records its provider), each with a one-line comment.
- [ ] **Step 4:** Run `python3 scripts/build_indexes.py --check && uv run pytest -q`. Expected: both pass. Then run `python3 scripts/check_secrets.py --all`. Expected: exit 0.
- [ ] **Step 5:** Commit: `Issue form, CI, templates and skills (plan in the issue, change file from the PR)`.

### Task 6: Instructions and README

**Files:**
- Create: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`
- Modify: `README.md` (replace the stub)

- [ ] **Step 1: `AGENTS.md`**, adapted from p3-m3's:
  - "The project in two sentences" for What Did My MP Say?
  - Read order: `knowledge/README.md` starting with `knowledge/sources/final-project-brief.md`, then the issue (its Plan section), decisions, learnings.
  - The same "every step the same way" loop.
  - The "Where things go" table without the plan-file row; the change file is "generated from the PR by `scripts/pr_to_change.py`".
  - Rules:
    - public repo;
    - stay in your slot;
    - every stage scores on its own fixed set in `eval/` and never changes it in a model PR;
    - the corpus is CC-BY-NC-ND, downloaded by script, never committed;
    - a wrong MP link must become "unknown";
    - a summary claim needs a cited utterance;
    - no laptop training;
    - `uv`;
    - one branch per issue.
  - The Layout table uses the paths and owners from the spec's repo layout.

  `CLAUDE.md` is p3-m3's, with the skills list. `GEMINI.md` and the copilot file point to AGENTS.md.
- [ ] **Step 2: `README.md`:**
  - What it is (3 sentences).
  - "Results at a glance: coming soon; every number will come from `eval/results/`".
  - Who does what: the slot table with D, R, M, G, C and A.
  - Start here: `uv sync`, `git config core.hooksPath .githooks`, `cp .env.example .env`, `gh issue list --assignee <you>`.
  - Folder guide.
  - Data and licences: the HF corpus CC-BY-NC-ND (never committed), Hansard PDFs from parliament.gh (never committed), and Wikipedia MP lists CC BY-SA (attributed in `common/mps.csv`'s README line).
  - Slides: link to the Drive folder `NLP-GROUP-1/final project/`.
- [ ] **Step 3:** Run `python3 scripts/build_indexes.py --check`. Expected: pass. Commit: `AGENTS.md and README`.

### Task 7: Decisions 0001–0006, then PR #1

**Files:**
- Create: `docs/decisions/0001-split-by-pipeline-stage.md`, `0002-owners.md`, `0003-day-1-contract.md`, `0004-workflow.md`, `0005-data-sources-and-licences.md`, `0006-compute-and-api-cost.md`

Every decision uses the template, `date: 2026-11-30`, and `decided-by: the group (WhatsApp, 2026-11-28/29)` unless stated.

- [ ] **Step 1:** Write the six records:
  - **0001** (Accepted): pipeline-stage split plus slot M; options from the spec's "Approaches considered"; mem0 considered and left out.
  - **0002** (Accepted, `decided-by: Joseph Etse (lead)`): Bernard on D per his own plan; the shuffle record from Global Constraints; Michael on M by group choice; R comes before M if time runs short.
  - **0003** (Proposed until all five members comment "ok" on issue #3): the contract exactly as in Task 9's Interfaces and Task 10's files, including the `utt_id` scheme, one `mp_id` per person, `;`-separated `name_variants` and the fixed topic list. Changing it needs a superseding decision.
  - **0004** (Accepted): the plan goes in the issue body, change files come from the PR, atomic notes need `title` and `ai-use`, indexes are generated, one branch per issue, and the `eval/results` rule. Dependencies: pandas, lxml, pytest; others need a decision. It records why: in Prosit 3 only the lead used the process.
  - **0005** (Accepted): the sources, licences and robots.txt facts from the spec's Constraints. Download scripts only. Day-1 sample text comes from PDFs opened by hand, with an IDs-plus-script fallback. The corpus defects (stripped digits, run-together words) are recorded. Commercial use would need a rebuild from the PDFs (NC).
  - **0006** (Proposed): Kaggle free T4s; no laptop training; the owner states the expected GPU or API cost in the issue before any run or evaluation; the spending ceiling is to be set by the group.
- [ ] **Step 2:** Run `python3 scripts/build_indexes.py && uv run pytest -q && python3 scripts/check_secrets.py --all`. Expected: all pass. Commit: `Decisions 0001-0006`.
- [ ] **Step 3:** `git push -u origin 1-repo-setup`, then run `gh pr create` with the PR template filled in. Who did it: "Joseph Etse (lead), with Claude Code". AI-use first line: "Claude Code ported the Prosit 3 scaffold and wrote the new scripts, templates and decisions from Joseph's approved design; Joseph reviews the PR". Then run `python3 scripts/pr_to_change.py <PR#>`, `python3 scripts/build_indexes.py`, commit `Change record for #1`, and push. Expected: CI is green on the PR. **Joseph merges.**

### Task 8: Knowledge folder (issue #2)

**Files:**
- Create: copies from `p3-m3/knowledge/` of `rag, hallucination, sparse-vs-dense-retrieval, tf-idf, word-embeddings, evals-choose-models, encoder-only-vs-decoder-only, chunk-long-input, human-in-the-loop, cite-claims-not-general-knowledge, measure-before-adding-complexity, save-every-result-to-a-file, code-is-liability, ablation-study, alignment-3h, ad-hoc-retrieval-vs-filtering, lora, peft, instruction-tuning, attention`; `knowledge/sources/` copies of `lecture-01…12`, `course.md`, `prosit-1.md`, `prosit-2.md`
- Create new: `knowledge/team.md`, `knowledge/environment.md`, `knowledge/sources/final-project-brief.md`, `knowledge/sources/lecture-13.md`, `knowledge/sources/lecture-14.md`

- [ ] **Step 1:** After `main` has #1 merged, run `git switch main && git pull && git switch -c 2-knowledge`. Copy the files. List dangling `[[links]]`: `grep -oh "\[\[[^]]*\]\]" knowledge -r | sort -u`, then compare against the existing file names. For each dangling link, either copy that note too (if it's general NLP) or unlink it to plain text. Expected: no dangling links remain.
- [ ] **Step 2:** Write `team.md`: the table of person, GitHub login and slot from Global Constraints, plus a where-things-live table (this repo, the issues, the Drive slides folder). Write `environment.md`: uv, the hook, `.env`, Kaggle and `gh` setup. Write `final-project-brief.md`: the brief's rubric and deliverables, the course-outline dates, Lecture 14's "approval required; process at most 10% of the 40%", and the viva testing lower-level understanding.
- [ ] **Step 3:** Summarise Lectures 13 and 14 with the `summarize-transcript` skill. The sources are `/Users/josetseph/Library/CloudStorage/OneDrive-Personal/KB/ashesi/notes/Natural Language Processing/Lectures/Lecture 13.md` and `Lecture 14.md`. `Lecture 15.md` is byte-identical to 14, so note that and skip it. Run the skill's privacy check.
- [ ] **Step 4:** Run `python3 scripts/build_indexes.py && python3 scripts/check_secrets.py --all`. Expected: both pass. Commit `Knowledge folder: Prosit 3 subset, final project brief, lectures 13-14`. Then open the PR and generate the change record (as in Task 7 Step 3). **Joseph merges.**

### Task 9: Contract types and loaders (issue #3)

**Files:**
- Create: `common/__init__.py`, `common/contracts.py`, `tests/test_contracts.py`

**Interfaces (decision 0003; every stage imports these):**

```python
SOURCES = ("corpus", "hansard_pdf")
LINK_METHODS = ("exact", "same_day", "parliament_list", "unknown")
STANCES = ("support", "oppose", "neutral")

@dataclass(frozen=True)
class MP: mp_id: str; name: str; name_variants: tuple[str, ...]; party: str; constituency: str; region: str; parliament: int; start_date: str; end_date: str | None
@dataclass(frozen=True)
class Utterance: utt_id: str; sitting_date: str; source: str; source_ref: str; speaker_raw: str; mp_id: str | None; link_method: str; text: str
@dataclass(frozen=True)
class Hit: utt_id: str; score: float
@dataclass(frozen=True)
class Claim: text: str; utt_ids: tuple[str, ...]
@dataclass(frozen=True)
class Answer: summary: str; claims: tuple[Claim, ...]

def read_mps(path) -> list[MP]
def read_utterances(path) -> list[Utterance]
def read_topics(path) -> list[str]
```

The module docstring lists each stage's function, and the stages implement them in their own folders:
- R: `search(query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]`
- G: `answer(question: str, hits: list[Hit]) -> Answer`
- M: `memo_answer(question: str) -> Answer` (claims may have empty `utt_ids`; that is the finding)
- C: `stance(text: str, topic: str) -> tuple[str, float]` and `topics(mp_id: str) -> list[tuple[str, dict[int, int]]]`
- A: `find_mp(place: str) -> list[MP]`

It also states the conventions:
- `utt_id` = `{source}:{YYYY-MM-DD}:{seq:05d}`;
- dates are ISO `YYYY-MM-DD`;
- an empty CSV cell means `None`;
- `name_variants` is `;`-separated in CSV.

- [ ] **Step 1: Failing tests** (CSV fixtures written to `tmp_path`):
  - `test_read_utterances_ok`: two valid rows (one linked with `exact`, one with an empty `mp_id` and `unknown`) → two `Utterance`s; the second has `mp_id is None`.
  - `test_link_mismatch_raises`: a row with `mp_id=x` and `link_method=unknown` → `ValueError` whose message contains `row 2`. The reverse case (empty `mp_id`, `exact`) also raises.
  - `test_bad_enum_raises`: `source=pdf` → `ValueError` naming `source`.
  - `test_bad_date_raises`: `sitting_date=18-11-2026` → `ValueError` naming `sitting_date`.
  - `test_missing_column_raises`: no `text` column → `ValueError` naming `text`.
  - `test_read_mps_variants_and_open_term`: `name_variants="A B;A. B."` → `("A B", "A. B.")`; an empty `end_date` → `None`; `parliament` → `int`.
  - `test_read_topics`: returns the `topic` column in file order.
- [ ] **Step 2:** Run `uv run pytest tests/test_contracts.py -q`. Expected: FAIL (module missing).
- [ ] **Step 3:** Implement with `csv.DictReader` (stdlib; no pandas here). Count row numbers from 2 so the header is row 1.
- [ ] **Step 4:** Run the tests. Expected: PASS. Commit: `Day-1 contract: shared types and validating CSV loaders`.

### Task 10: MP list, topics and the question file (issue #3)

**Files:**
- Create: `scripts/build_mps.py`, `tests/test_build_mps.py`, `tests/fixtures/mps_table.html` (a hand-made 4-row table in the Wikipedia page's column layout), `common/mps.csv`, `common/topics.csv`, `eval/questions.csv`, `eval/README.md`

**Interfaces:**
- Consumes: `read_mps` and `read_topics` from Task 9.
- Produces:
  - `slug(name: str) -> str`;
  - `clean_name(name: str) -> str` (drops titles `Hon., Dr., Prof., Mr., Mrs., Ms., Rev., Alhaji, Hajia, Nana, Ing., Esq.`, plus footnote marks like `[a]`);
  - `name_variants(name: str) -> list[str]`;
  - `table_to_mps(html: str, parliament: int, start_date: str) -> list[dict]`;
  - CLI: `uv run python scripts/build_mps.py` fetches the Wikipedia page "List of MPs elected in the 2024 Ghanaian parliamentary election" and writes `common/mps.csv` (9th Parliament, `start_date=2025-01-07`, empty `end_date`).

- [ ] **Step 1: Failing tests:**
  - `test_clean_name`: `"Hon. Dr. Francis Kwaku Owusu-Adjapong[a]"` → `"Francis Kwaku Owusu-Adjapong"`.
  - `test_slug`: → `"francis-kwaku-owusu-adjapong"`; `"Ɛfua Ɔsei"` → ASCII-only, no empty slug.
  - `test_name_variants`: includes `"Francis Kwaku Owusu-Adjapong"`, `"F. K. Owusu-Adjapong"` and `"Owusu-Adjapong"`; no duplicates.
  - `test_duplicate_names_get_unique_ids`: two fixture rows with the same name in different constituencies → ids `x` and `x-2`.
  - `test_table_to_mps_fixture`: the fixture HTML → 4 dicts with every `mps.csv` column, `parliament == 9`, and party and constituency taken from their columns.
  - `test_written_csv_loads`: write the rows to `tmp_path`, then `read_mps` loads them without error.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Use `pandas.read_html(io.StringIO(html))` and pick the table that has constituency, member and party columns. Before writing the fixture, open the live page and check the real column names and region grouping. Fetch with `urllib.request` and a generic User-Agent (`nlp-group-1-capstone/0.1`).
- [ ] **Step 4:** Run the tests. Expected: PASS. Run the CLI once (one HTTP request). Expected: `common/mps.csv` has **276** rows, and `read_mps` loads it. If the count differs, record why in decision 0003 (e.g. vacant seats or by-elections) rather than padding.
- [ ] **Step 5:** Write `common/topics.csv` with columns `topic,description`. Use these 15 topics, each with a one-sentence description used by labellers and zero-shot prompts:
  1. roads and transport
  2. health
  3. education
  4. energy and electricity
  5. agriculture
  6. security and policing
  7. economy and budget
  8. jobs and youth
  9. water and sanitation
  10. galamsey and environment
  11. housing
  12. corruption and accountability
  13. local government and decentralisation
  14. sports and culture
  15. foreign affairs and trade
- [ ] **Step 6:** Write `eval/questions.csv`, header only: `qid,question,mp_id,topic,relevant_utt_ids` (`relevant_utt_ids` is `;`-separated). Write `eval/README.md`: one fixed set per stage, owners (R owns `questions.csv`, used by G, A and M), and "never change a test set in a model PR".
- [ ] **Step 7:** Run `uv run pytest -q && python3 scripts/build_indexes.py --check && python3 scripts/check_secrets.py --all`. Expected: all pass. Commit `Day-1 contract: 9th Parliament MP list, topic list, question file`. Open the PR (Closes #3) and generate the change record. Then comment on #3 asking each owner to reply "ok" to decision 0003. **Joseph merges once all five have replied**; then decision 0003 becomes Accepted in a one-line follow-up commit, and #5 (Bernard's sample) is unblocked.
