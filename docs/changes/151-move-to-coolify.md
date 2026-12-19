---
title: Move the live app to the class Coolify server
owner: Joseph Delali Kodzo Etse.
issue: "#151"
pr: "#152"
ai-use: Joseph asked for the move and copied the data to the server; Claude Code did the packaging, setup, checks and write-up.
---

# Move the live app to the class Coolify server

## What changed

The live app now runs on the class Coolify server at https://nlp1-mp.asumics.online, so the Google Cloud VM can be deleted.

- `Dockerfile` and `.dockerignore`: Coolify builds the app from these. The speeches, index, pledges and voice model are never in the image; they are in a server folder mounted at `/app/data`.
- README, the app's docstring and the report's source name the new address. The README lists the environment variables and what the data folder holds.
- `deploy/setup_server.sh`, which set up the VM, is removed.

The VM is still running. Deleting it is a separate step for Joseph.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Joseph asked for the move and copied the data to the server; Claude Code did the packaging, setup, checks and write-up.
- What AI did: Claude Code wrote the Dockerfile and the two check scripts, set the app up through Coolify's API, and wrote the decision, the result and the README section.
- What I did myself: chose to move, ran the script that copied the data over SSH.
- How the AI's part was checked: the same two typed questions and one spoken one on both sites gave the same 8 speeches in the same order and the same transcript. 209 tests pass.

## Produced

- Decision `docs/decisions/0020-move-to-the-class-coolify-server.md` (supersedes 0008)
- Result `eval/results/a-coolify/run.md`
