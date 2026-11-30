---
title: A lighter workflow than Prosit 3, so everyone uses it
status: Accepted
date: 2026-11-30
decided-by: Joseph Etse (lead), approved design of 2026-11-29
ai-use: Claude proposed the changes from Prosit 3's GitHub history; Joseph approved them
---

# 0004. A lighter workflow than Prosit 3, so everyone uses it

## Context

In Prosit 3, all 5 merged PRs were the lead's; ten days in, the other members had no merged work and 11 of 17 issues were open. Separate plan files, change files and full frontmatter on every note were too much. The traceability was still worth having: who did what, how AI was used, and where every number came from.

## Options considered

- Copy Prosit 3's workflow as it was.
- Drop most of it (just README and issues).
- **Keep the records, make each one cheaper to write** (chosen).

## Decision

- **GitHub issues** for all work. **The plan goes in the issue body** (steps, alternatives, failure cases, cost, "done when"). No `docs/plans/` folder.
- **One branch per issue** (`<issue#>-<slug>`), merged by PR.
- **The change record is generated from the PR text:** the PR template asks what changed, who did it, how AI was used and what was produced, and `scripts/pr_to_change.py` writes `docs/changes/<branch>.md` from it. It refuses if the AI-use section is empty.
- **Atomic notes** in `knowledge/` and `learnings/`, one idea or finding per file. Frontmatter needs only `title` and `ai-use`.
- **Generated indexes** (`scripts/build_indexes.py`); CI fails if one is stale.
- **Every number in the report comes from `eval/results/`.**
- **Dependencies:** pandas, lxml and pytest from day 1. Any other dependency needs a decision record (usually in the stage that needs it).

## Consequences

- Writing a PR and writing the change record are one step.
- The member-contributions section of the report can be built from `docs/changes/`.
- Members who don't use Claude Code can still follow everything by hand: the skills are plain Markdown.
