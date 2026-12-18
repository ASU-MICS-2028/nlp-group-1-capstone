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
| `references.bib` | References (every entry checked), cited as `[@key]` | — |
| `ieee.csl` | IEEE citation style (Zotero style repository, CC BY-SA 3.0) | — |

**Build:** `uv run --with pypandoc_binary python report/build.py` (needs `brew install tectonic`). It writes an IEEE-format PDF (IEEEtran, two columns, numbered references) and a Word copy to the team Drive (`NLP-GROUP-1/final project/report/`) and prints the PDF's page count. The body must end by page 7 (on 18 Dec, in IEEE format, the body ended on page 5 and the references ran to page 7). Word style: `reference.docx`, made by `make_style.py`.

Rules: plain words, every number from a saved run in `eval/results/`, cite every source with its key from `references.bib`, for example `[@lewis2020]`.
