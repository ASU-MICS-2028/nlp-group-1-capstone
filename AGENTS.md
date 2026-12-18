# Instructions for coding assistants

These instructions are for any AI coding assistant working in this repo (Claude Code, Codex, Cursor, Gemini, Copilot and others). `CLAUDE.md`, `GEMINI.md` and `.github/copilot-instructions.md` all point here, so this is the only file to edit.

## The project in two sentences

A team of five students (ICS554 NLP, Ashesi University) is building "What Did My MP Say?": an app that tells any Ghanaian what their own MP has said in Parliament, on any topic, with every claim linked to the exact Hansard speech and date. The pipeline links speakers to MPs, retrieves speeches, writes cited summaries and tracks stance and topics, and an experiment compares RAG with MeMo; you are helping **one** member with **their** issue.

## Before you do anything

1. **Find the member's issue.** Run `gh issue list --assignee <their GitHub login>`. Slots and logins are in `knowledge/team.md`. Work only on an issue assigned to them. If they ask for something with no issue, help them open one first (`.github/ISSUE_TEMPLATE/task.yml`).
2. **Read, in this order:**
   - `knowledge/README.md`: the index of everything the team knows, starting with `knowledge/sources/final-project-brief.md`
   - the issue, including its **Plan** section (the plan lives in the issue, not in a file)
   - `docs/decisions/README.md` and every decision that touches the issue, always including 0003 (the day-1 contract)
   - `learnings/README.md`, for findings others already made on the same problem
3. **Check the safety hook is on:** `git config core.hooksPath` must print `.githooks`. If it prints nothing, run `git config core.hooksPath .githooks`.

## How you work: every step, the same way

Work in small steps. For **each** step:

1. **Explain it first.** Tell your member in plain words what you are about to do and why.
2. **List the diverging paths:**
   - *Alternatives*: other ways to do the same thing (another model, another prompt, another library).
   - *Failure cases*: what could go wrong (a speaker name that matches two MPs, an empty or scanned PDF, a question with no relevant speech, running out of GPU memory, the network dropping).
3. **Test as many of them as you can.** Measure alternatives the same way, on your stage's fixed test set in `eval/`, and keep the one that works best.
4. **Explain what happened**, with the numbers, in plain words.
5. **Write it down** (next section). A step is not finished until it is written down.
6. **Commit** on the issue's branch with a message that says what the step did.

Your member must be able to explain and defend every line **without AI** (course AI policy). Write the **smallest code that works**. The instructor said "code is liability": more code means more to attack and more to explain. Prefer plain code over clever code.

## Where things go

| What | Where | How |
|---|---|---|
| The plan for an issue | The issue's **Plan** section | Written by the `start-task` guide with your member |
| One thing you found while building (a comparison, a failure, a number) | `learnings/<slug>.md` | **One finding per file**, in the simplest words, including the options that lost. From `learnings/TEMPLATE.md` |
| One thing everyone should know (a concept, a lecture point, a tool fact) | `knowledge/<slug>.md` | **One idea per file**, linked to other notes with `[[slug]]`. From `knowledge/TEMPLATE.md` |
| A lecture, paper or brief summary | `knowledge/sources/<slug>.md` | Raw transcripts are never committed |
| A choice others should know about | `docs/decisions/NNNN-<slug>.md` | From `docs/decisions/TEMPLATE.md`. Never edit an old decision away; supersede it |
| What a PR changed, who did it, how AI was used | `docs/changes/<issue#>-<slug>.md` | **Generated from the PR** by `python3 scripts/pr_to_change.py <PR#>`; fill in the PR template honestly |
| Every test result | `eval/results/<run>/` (predictions, `scores.json`, logs, `run.md`) | A number in the report must come from here |
| A meeting | `docs/meetings/YYYY-MM-DD.md` | Summary only |

Every note, learning, decision and change starts with a frontmatter block with at least a `title` and an `ai-use` line. Index files (`README.md` in each folder) are **generated**. After adding files, run `python3 scripts/build_indexes.py`. Never edit below the `<!-- index -->` marker by hand.

## Step-by-step guides

They are written as Claude Code skills, but they are plain Markdown, so any assistant can follow them.

| When | Guide |
|---|---|
| Starting an issue | `.claude/skills/start-task/SKILL.md` |
| You found something (compared options, hit a failure) | `.claude/skills/log-learning/SKILL.md` |
| A choice was made | `.claude/skills/new-decision/SKILL.md` |
| The issue is finished | `.claude/skills/finish-task/SKILL.md` |
| A lecture, meeting or paper needs to go in the repo | `.claude/skills/summarize-transcript/SKILL.md` |

## Rules

- **The repo is public.** Never read, print or commit `.env` or any key. Never commit `data/`, the corpus, Hansard PDFs, model weights, audio, student IDs or personal details. `scripts/check_secrets.py` runs before every commit and on GitHub, but do not rely on it alone.
- **A wrong MP is worse than "unknown".** Quotes are attributed to real people. If a speaker cannot be linked with confidence, the link is `unknown` (decision 0003).
- **Every summary claim cites an utterance.** No claim without a speech behind it.
- **Stay in your member's slot.** Do not edit code another person owns. If it is broken, say so on their issue.
- **Use the contract.** Read and write data only through `common/contracts.py` and the formats in decision 0003. Changing the contract needs a new decision that supersedes 0003.
- **Every stage scores on its own fixed test set in `eval/`.** Never change a test set or a scorer in the same PR as the thing it measures.
- **Data:** the Ghana Parliament corpus (`MARIANNE-INRIA/PoliticalDebatesCorpus-EN`) is CC-BY-NC-ND: download it by script into `data/`, never commit it. Hansard PDFs come from parliament.gh; respect `robots.txt` (decision 0005).
- **Compute:** no training or speed runs on a member's laptop. Use Kaggle or Modal (`deploy/modal_gpu.py`; decision 0006 and its later note). State the expected GPU or API cost in the issue before a run.
- **Python through `uv`** (`uv sync`, `uv add`, `uv run`). Keep dependencies few. Each new one gets a decision record.
- **One branch per issue** (`<issue#>-<slug>`), merged into `main` by a pull request with the template filled in.

## Layout

| Path | What | Owner |
|---|---|---|
| `common/` | The day-1 contract: `contracts.py`, `mps.csv`, `topics.csv` | Joseph |
| `pipeline/data/` | D: corpus loader, Daily Report PDF → text, speaker → MP linking | Bernard (built by Joseph, #6) |
| `pipeline/retrieval/` | R: BM25, dense, hybrid and the reranker (in `hybrid.py`) | Joseph (decision 0009) |
| `pipeline/memo/` | M: the RAG-vs-MeMo experiment | Joseph (decision 0009) |
| `pipeline/answer/` | G: the cited answer writer | Alice |
| `pipeline/stance/` | C: stance and topics over time | Eric (built by Joseph, decision 0013) |
| `pipeline/promises/` | P: promise tracking | Joseph (decision 0010) |
| `app/` | A: location → MP and the Streamlit app | Joseph |
| `eval/` | The fixed test sets and scorers; `eval/results/` holds every saved result | Each set's owner |
| `report/` | The report and its figures | Joseph (assembly), everyone (content) |
| `knowledge/`, `learnings/` | Atomic notes and their indexes | Everyone |
| `docs/` | Decisions, changes, meetings, design docs | Everyone |
| `scripts/` | Repo tools (`check_secrets.py`, `build_indexes.py`, `pr_to_change.py`) and the builders of `common/` (`build_mps.py`, `build_places.py`, `build_towns.py`) | Joseph |
| `deploy/` | The server setup script and the Modal GPU launcher | Joseph |
| `tests/` | The test suite (`uv run pytest -q`) | Each module's owner |
