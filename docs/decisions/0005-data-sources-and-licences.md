---
title: Data sources, licences and what never goes in the repo
status: Accepted
date: 2026-11-30
decided-by: the group (WhatsApp, 2026-11-28/29)
ai-use: Claude checked the dataset page, the corpus's first rows and parliament.gh's robots.txt on 2026-11-29
---

# 0005. Data sources, licences and what never goes in the repo

## Context

The repo is public, and the data comes from three places with different terms.

## Options considered

- Commit a cleaned copy of the data for convenience: breaks the corpus licence (no derivatives) and puts scraped PDFs in a public repo.
- **Download scripts only, with a small hand-made sample** (chosen).

## Decision

- **2005 – Jul 2024:** `MARIANNE-INRIA/PoliticalDebatesCorpus-EN` on Hugging Face, file `africa.csv`, rows whose ID starts `GhanaParliament_`. Not gated. Columns `ID, date, speaker, text`. **CC-BY-NC-ND 4.0**: fine for coursework; downloaded by script into `data/`, never committed. The speaker field has a name only, no party or constituency.
- **Known defects** seen in the first rows: **digits are stripped** ("born in Cape Coast on th September, .") and **words run together** ("mygreat privilege"). Summaries from this period cannot quote figures.
- **Aug 2024 onward:** daily Hansard PDFs listed at `parliament.gh/docs?type=HS` (newest seen: 18 Nov 2026). `robots.txt` disallows `/epanel/`, `/register9/`, `/infomax/` and `/onsite/`. PDF links are relative (`pb/<date>.pdf`) and resolved by page JavaScript; where they are served from is checked in issue #6. If they sit under a disallowed path, we email the Hansard Department or download by hand. The listing has duplicate entries, so the scraper removes duplicates. PDFs are never committed.
- **Day-1 sample text** comes from 3–5 PDFs **opened by hand** in the site's viewer, not from the HF corpus. Fallback: commit only `utt_id`s plus a script that fills in the text from the corpus locally.
- **MP lists:** Wikipedia, CC BY-SA 4.0, with attribution.
- The guard (`scripts/check_secrets.py`) blocks `data/`, `africa.csv` and every PDF outside `report/`.

## Consequences

- Anyone can rebuild the data from scripts; nobody can get it from the repo.
- A public app that serves summaries derived from the corpus is a grey area under "no derivatives"; this goes in the ethics section.
- **Commercial use** (see issue #25) cannot use the corpus at all (NC). A commercial version would have to be rebuilt from the Hansard PDFs.
