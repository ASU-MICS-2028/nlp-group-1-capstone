# What Did My MP Say?

ICS554 Natural Language Processing, Ashesi University, final project. NLP Group 1: Michael Boadi, Joseph Etse, Alice Kara-Acquah, Bernard Marfo, Eric Sunu.

An app that tells any Ghanaian what their own MP has said in Parliament, on any topic, with proof. You give a place and a question ("What has my MP said about roads?"). It finds your MP, then writes a short summary of what they said, with every claim linked to the exact Hansard speech and date, plus their most-discussed topics and their stance over time. The Hansard is public but practically unread, so closing that gap is an NLP problem: linking speakers to MPs, retrieval, cited summaries and stance detection over a large, messy archive. We also compare RAG with MeMo ("Memory as a Model", 2026), which stores a corpus in a small fine-tuned model instead of a search index.

## Results at a glance

Every number comes from a saved run in [`eval/results/`](eval/results/README.md). Labels are machine-drafted unless a run says otherwise; hand checks are in progress (#7, #13, #62).

| Stage | Result | Run |
|---|---|---|
| Speaker → MP linking | 83.0% of named-member speeches linked; 60/60 spot-checked links correct | [d-corpus-linking](eval/results/d-corpus-linking/run.md) |
| Daily Reports since Jul 2024 | 214 sittings → 56,135 speeches; 88.9% of named-member speeches linked; 30/30 spot-checked links correct | [d-hansard](eval/results/d-hansard/run.md) |
| Retrieval (nDCG@10, filtered to the MP) | BM25 0.426 → BM25 + stemming + MiniLM reranker 0.597 (the app since decision 0012) → hybrid + reranker 0.641 | [r-retrieval](eval/results/r-retrieval/run.md) |
| Cited answers | 63/63 claims cite a retrieved speech; 58/63 supported; 3/3 off-topic questions refused | [g-cited-answers](eval/results/g-cited-answers/run.md) |
| RAG vs MeMo | claims a speech supports: RAG 75–82%, MeMo 2–3%; MeMo answered questions with no answer in the record | [m-rag-vs-memo](eval/results/m-rag-vs-memo/run.md) |
| Promise tracking | pledge precision 0.75, recall 0.86; follow-up link precision 0.78 | [p-promises](eval/results/p-promises/run.md) |
| Promises in the Daily Reports | 819 candidates → 119 pledges from 38 MPs (Sonnet-confirmed), 114 later mentions; US$0.44 | [p-promises-hansard](eval/results/p-promises-hansard/run.md) |
| Location → MP | right seat in the list 62.5%; exact 50% (48 places) | [a-find-mp-verified](eval/results/a-find-mp-verified/run.md) |
| Stance toward the government | macro-F1 vs Opus labels: Haiku zero-shot 0.85 (0.79 before it was told who governed on the date), DeBERTa NLI zero-shot 0.54 (120 speeches) | [c-stance](eval/results/c-stance/run.md) |
| Topics over time | zero-shot bge-base: a named topic is right about 6 in 10 times | [c-topics](eval/results/c-topics/run.md) |

**Live:** https://34-38-179-68.sslip.io (one Google Cloud VM, decision 0008).

## Start here

1. Install [uv](https://docs.astral.sh/uv/), then run `uv sync`.
2. Turn on the safety hook: `git config core.hooksPath .githooks`.
3. Run `cp .env.example .env` and fill it in (never commit it).
4. Build the data and run the app (about 4 minutes the first time; nothing here is committed):
   ```
   uv run python -m pipeline.data.download_corpus
   uv run python -m pipeline.data.build_corpus
   uv run python -m pipeline.retrieval.bm25
   uv run streamlit run app/streamlit_app.py
   ```
5. Find your work: `gh issue list --assignee <your GitHub login>`. With Claude Code, say "start #N".

More setup is in [`knowledge/environment.md`](knowledge/environment.md). AI assistants read [`AGENTS.md`](AGENTS.md).

## Voice questions (optional)

Copy the fine-tuned Prosit 3 Whisper-small checkpoint folder from the team Drive to the app host. Set `WHISPER_MODEL_DIR` to the local folder in Streamlit's process environment. For a local run:

```bash
WHISPER_MODEL_DIR=/path/to/checkpoint uv run streamlit run app/streamlit_app.py
```

On the VM, set `Environment="WHISPER_MODEL_DIR=/path/to/checkpoint"` under `[Service]` in a drop-in for `mpapp.service` and restart the service. The `mpapp` user needs read access to the checkpoint. Leave the variable unset to run with text input alone.

Choose a constituency, record up to 30 seconds, click **Transcribe**, then edit the question and click **Search**. The app loads the checkpoint on the first transcription and processes the recording in memory on the host CPU.

## Folder guide

| Folder | What is in it |
|---|---|
| [`knowledge/`](knowledge/README.md) | What the team knows, one idea per file: lectures, the brief, retrieval and LLM concepts, setup |
| [`learnings/`](learnings/README.md) | What we found while building, one finding per file, including the options that lost |
| [`docs/decisions/`](docs/decisions/README.md) | Numbered decision records |
| [`docs/changes/`](docs/changes/README.md) | One change record per merged PR |
| `common/` | The day-1 contract every stage uses: shared types, the MP list, the topic list |
| `samples/` | A small sample of utterances in the final format |
| `pipeline/` | One folder per stage: `data/`, `retrieval/`, `memo/`, `answer/`, `stance/` |
| `app/` | Location → MP, and the Streamlit app |
| [`eval/`](eval/README.md) | Fixed test sets and scorers; [`eval/results/`](eval/results/README.md) holds every saved result |
| `report/` | The report |

Slides live in the group's shared Drive (`NLP-GROUP-1/final project/`).
The team's copy of `data/` (speeches, index, Daily Report PDFs, promises) is there too, in `NLP-GROUP-1/final project/data/`: copy it into your clone as `data/` instead of rebuilding it. Never commit it.

## Data and licences

- **Ghana Parliament speeches, 2005 – Jul 2024:** [`MARIANNE-INRIA/PoliticalDebatesCorpus-EN`](https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN), `africa.csv`, CC-BY-NC-ND 4.0. Downloaded by script into `data/` and **never committed**.
- **Hansard, Sep 2024 – Nov 2026:** 214 Daily Report PDFs from [parliament.gh](https://www.parliament.gh/docs?type=HS), downloaded by hand because `robots.txt` disallows `/epanel/` (list: `eval/results/d-hansard/links.csv`), parsed by `pipeline/data/parse_hansard.py` (decision 0015). Public record; the PDFs and the parsed table are **never committed**.
- **MP lists:** Wikipedia (CC BY-SA 4.0), saved in `common/mps.csv` with attribution.

Details and limits: [decision 0005](docs/decisions/0005-data-sources-and-licences.md).
