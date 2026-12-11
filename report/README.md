# The report

4–7 pages, excluding references and images (brief: `knowledge/sources/final-project-brief.md`), with the repo link on page 1. One file per section; `build.py` joins them.

| File | Section | Grade weight |
|---|---|---|
| `00-front.md` | Title, team, repo and app links | — |
| `01-problem.md` | Problem identification | 10% |
| `02-literature.md` | Literature review | 15% |
| `03-solution-and-evaluation.md` | Solution and evaluation | 50% |
| `04-ethics.md` | Ethical analysis | 10% |
| `05-contributions.md` | Each member's contribution | — |
| `references.md` | References (APA, every entry checked) | — |

**Build:** `uv run --with pypandoc_binary python report/build.py`. It writes the Word file and a PDF to the team Drive (`NLP-GROUP-1/final project/report/`) and prints the page count. The body must end by page 7 (it ended at page 7, line 35 of 10 on 11 Dec). Style: `reference.docx`, made by `make_style.py`.

**Adding your extension (#80–#84):** replace your "To add" block in `03-solution-and-evaluation.md` (and in `04-ethics.md` for #81 and #82) with 80–120 words and at most one small table: what you compared, on what data, the main number, and one limit. Name your `eval/results/` folder in brackets. Every number must come from your `run.md`. Then fill your row in `05-contributions.md`.

Rules: plain words, every number from a saved run in `eval/results/`, cite papers with author and year.
