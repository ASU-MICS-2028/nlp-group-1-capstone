---
title: Remove worktree links committed by mistake
owner: Joseph Etse
issue: "#58"
pr: "#59"
ai-use: Claude made the mistake and this fix.
---

# Remove worktree links committed by mistake

## What changed

Removes the two `.claude/worktrees/agent-*` links that commit 03ebef4 put on main by mistake (they held only a commit ID each, no files) and git-ignores `.claude/worktrees/` so agent worktrees can never be committed again. That commit, and 89862a4, were change records committed straight to main instead of on their PR branches, because those branches were checked out in the agents' worktrees; their content is correct.

## Who did it

Joseph Etse

## AI use

- Claude made the mistake and this fix.

- What AI did: removed the links, added the ignore line.
- What I did myself: nothing; reported to me.
- How I checked: `git ls-files -s | grep worktrees` is empty; tests pass.

## Produced

none
