---
title: Host the app on one new Google Cloud VM, as Prosit 2 did
status: Superseded by 0020
date: 2026-12-05
decided-by: Joseph (lead), for the group
ai-use: Claude laid out the options and set up the server; Joseph chose a new VM
---

# 0008. Host the app on one new Google Cloud VM, as Prosit 2 did

## Context

The app must run live on a public link for the demo and the report. Prosit 2 already ran a server on Google Cloud (its decision 0047).

## Options considered

- **A new e2-medium VM** in the same Google Cloud project as Prosit 2's server, with Caddy in front. About $25–30 a month. The app is separate from Prosit 2, so neither can break the other.
- **Reuse Prosit 2's server** (`platform`). No extra cost, but our app needs about 2 GB of memory for the speeches and the index, and that server already runs Prosit 2's backends in 4 GB.
- **A managed service (Cloud Run).** No server to look after, but the 600 MB corpus and the index would have to be rebuilt or mounted on every cold start.

## Decision

A new VM, `mpapp`: e2-medium (2 shared CPUs, 4 GB), Ubuntu 24.04, 30 GB disk, `europe-west1-b` (Belgium), fixed IP 34.38.179.68. Caddy serves it with HTTPS at `https://34-38-179-68.sslip.io`. `deploy/setup_server.sh` builds the data on the server and runs the app as a systemd service.

## Consequences

- The corpus (CC BY-NC-ND) is downloaded onto the server by the pipeline and never committed.
- The setup ran through the VM's startup script (it fetches `deploy/setup_server.sh` from `main`), because the laptop's sandbox cannot use the SSH key. The startup script is removed after a successful setup, so a reboot does not rebuild everything.
- To update the server: put the startup script back and reset the VM, or SSH in and run `bash setup_server.sh 34-38-179-68.sslip.io`.
- One server is one point of failure. No backups are needed: everything on it can be rebuilt from the repo.
- The Claude key goes in `/home/mpapp/repo/.env` on the server only (not yet: the key we have is rejected).
