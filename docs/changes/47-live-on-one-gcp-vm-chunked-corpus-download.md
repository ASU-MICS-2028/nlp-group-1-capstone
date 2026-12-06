---
title: Live on one GCP VM; chunked corpus download
owner: Joseph Etse
issue: "#47"
pr: "#48"
ai-use: Claude created the VM, ran the setup and fixed the downloader; Joseph chose a new VM in the Prosit 2 project.
---

# Live on one GCP VM; chunked corpus download

## What changed

The app is live at https://34-38-179-68.sslip.io on a new Google Cloud VM (`mpapp`, e2-medium, Belgium, fixed IP), recorded in decision 0008. The server builds its own data with `deploy/setup_server.sh`. Deploying exposed a download problem: from Google Cloud, Hugging Face's file server rejects one 600 MB request and cuts each reply after about 1 MB. `pipeline/data/download_corpus.py` now fetches 8 MB byte ranges, keeps the bytes of a cut reply and carries on, and retries a failed range up to 5 times.

## Who did it

Joseph Etse

## AI use

- Claude created the VM, ran the setup and fixed the downloader; Joseph chose a new VM in the Prosit 2 project.

- What AI did: decision 0008, the VM and fixed IP (gcloud), setup through the VM's startup script, the chunked downloader and its 2 tests (seen failing first).
- What I did myself: chose a new VM over reusing Prosit 2's server.
- How I checked: 101/101 tests pass; the server log shows 601 MB saved, 346,173 utterances and 326,637 indexed speeches; the site returns 200, `/_stcore/health` says ok, and the websocket upgrade returns 101.

## Produced

- [docs/decisions/0008-host-on-one-gcp-vm.md](docs/decisions/0008-host-on-one-gcp-vm.md)
