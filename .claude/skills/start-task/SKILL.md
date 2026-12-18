---
name: start-task
description: Use when a team member starts work on a GitHub issue (e.g. "start #8", "let's begin my stage", "what should I work on"). Checks it is theirs and unblocked, writes the plan into the issue itself and makes the branch, before any code is written.
---

# Start a task

Explain each step to your member as you do it.

1. **Find the issue.** If they gave no number, run `gh issue list --assignee <their login>` (logins are in `knowledge/team.md`) and ask which one. Read it with `gh issue view N`. If it is not assigned to them, stop and say so.
2. **Is it unblocked?** Read its "Blocked by". For each `#M`, check that `gh issue view M` is closed, or that what they can start now is clear (for example, "build on the Drive copy of `data/` now, switch to the rebuilt data once #6 lands"). Otherwise stop and name what it is waiting on.
3. **Read before building:**
   - `knowledge/README.md`: the notes that touch this issue (and `knowledge/sources/final-project-brief.md` if they have not read it);
   - `docs/decisions/README.md`: every decision that touches it, always including 0003 (the day-1 contract);
   - `learnings/README.md`: what others already found on the same problem.
4. **Make the branch** from an up-to-date `main`: `git switch main && git pull && git switch -c <N>-<short-slug>`. One branch per issue.
5. **Write the plan into the issue**, not into a file. Go through it with your member:
   - the steps;
   - for each important step, the **alternatives** worth comparing, and how (same test set in `eval/`, same scorer);
   - the **failure cases** worth testing;
   - the **expected cost** of every GPU run or paid API call (hours, USD);
   - "Done when", kept from the issue.

   Save it: `gh issue view N --json body -q .body > /tmp/issue-N.md`, replace the Plan section in that file, then `gh issue edit N --body-file /tmp/issue-N.md`.
6. Work through the plan one step at a time, as `AGENTS.md` describes.
