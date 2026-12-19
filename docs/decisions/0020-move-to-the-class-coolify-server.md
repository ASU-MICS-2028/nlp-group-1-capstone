---
title: Move the app from the Google Cloud VM to the class Coolify server
status: Accepted
date: 2026-12-19
decided-by: Joseph Delali Kodzo Etse
ai-use: Claude Code packaged the app, measured it, set it up in Coolify and compared the two sites; Joseph asked for the move to stop the VM's cost and copied the data across
---

# 0020. Move the app from the Google Cloud VM to the class Coolify server

## Context

The VM `mpapp` (decisions 0008 and 0015: e2-standard-2, 2 shared CPUs, 8 GB) runs all day and costs money after the project has finished. The class now has its own Coolify server, `asumics-apps` (4 CPUs, 8 GB, no GPU), shared by every group. The VM has no GPU either, so the models already run on a CPU.

## Options considered

- **Keep the VM.** Nothing changes, and the cost goes on.
- **A smaller VM.** Cheaper, but the app froze on 4 GB before (decision 0015).
- **The class Coolify server.** No cost to us. The app shares the memory with other groups' apps, so it needs a limit: it peaks at 2.7 GB with voice (`eval/results/a-coolify/`).

## Decision

The app runs on `asumics-apps` at https://nlp1-mp.asumics.online, built from the `Dockerfile`, with a 3 GB memory limit. This supersedes 0008, and the machine type in 0015.

The licensed speeches, the index, the pledges and the voice model are copied to a folder on the server and mounted at `/app/data`. They are never in the image or the repo. Keys are Coolify environment variables. `deploy/setup_server.sh` is removed.

## Consequences

- Both sites gave the same 8 speeches in the same order on both test questions, and heard the same spoken one.
- A push to `main` redeploys the app. The first visit after that waits about a minute while the speeches load.
- 3 GB is above the playbook's 1 GB, so the class must be told. If the server runs short, unset `WHISPER_MODEL_DIR`: without English voice the app peaks at about 1.8 GB.
- The old address, `34-38-179-68.sslip.io`, is tied to the VM's IP and stops working when the VM and IP are deleted. Copies of the report made before this change carry it.
- Older results and records keep the old address, because that is where they were run.
