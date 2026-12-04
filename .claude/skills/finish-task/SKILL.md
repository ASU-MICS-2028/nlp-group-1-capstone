---
name: finish-task
description: Use when a member believes their issue is done (e.g. "#8 is finished", "open the PR", "mark this done"). Checks "Done when" really holds, opens the PR with who did what and how AI was used, and generates the change file from the PR.
---

# Finish a task

1. **Check "Done when" literally.** Read the checklist in the issue and check each item **by running something**, not by assuming. If anything is not true yet, say what is missing and stop.
2. **Check the write-up is complete:**
   - every comparison and failure found has a note in `learnings/`;
   - every choice made has a record in `docs/decisions/`;
   - every reported number has a folder in `eval/results/` with a `run.md`.

   Fill any gap now, with your member.
3. **Run the checks:** `python3 scripts/build_indexes.py` and `uv run pytest -q`. Both must pass. Commit: `Finish #N: <title>`, then `git push -u origin <branch>`.
4. **Open the PR** with the body from `.github/pull_request_template.md`. Fill it in **with your member**, asking, never guessing:
   - **What changed:** in plain words;
   - **Who did it:** their name first, then anyone who helped;
   - **AI use:** a one-line summary first, then what AI did (which parts, which tool), what they did themselves, and how they checked the AI's part. Write it honestly; the course AI policy depends on it;
   - **Produced:** links to learnings, decisions and results.
   - **Viva check:** ask once, "Can you explain every line of this PR without AI?" Add their answer as the last line of the body: `Viva check: yes` or `Viva check: not yet (<which parts>)`. It is a reminder, not a gate: open the PR either way.

   `gh pr create --title "<title>" --body-file <file>`.
5. **Generate the change file from the PR:** `python3 scripts/pr_to_change.py <PR#>`, then `python3 scripts/build_indexes.py`. Commit `Change record for #N` and push. If the script refuses, the PR body is missing something: fix the PR (`gh pr edit`) and run it again.
6. **If GitHub says the PR conflicts in a `README.md` index** (two PRs added files at once): `git merge origin/main` locally. The indexes merge on their own (`.gitattributes`: `merge=union`). Then run `python3 scripts/build_indexes.py`, commit and push.
7. **Say what is next:** once it merges, comment on any issue that was waiting on this one (`gh issue comment M --body "#N is merged: …"`).
