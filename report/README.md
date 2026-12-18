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

**Build:** `uv run --with pypandoc_binary python report/build.py`. It writes the Word file and a PDF to the team Drive (`NLP-GROUP-1/final project/report/`) and prints the page count. The body must end by page 7 (on 18 Dec the body ended on page 7, references on pages 8 to 10). Style: `reference.docx`, made by `make_style.py`.

Rules: plain words, every number from a saved run in `eval/results/`, cite papers with author and year.
