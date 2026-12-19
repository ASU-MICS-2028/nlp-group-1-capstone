# Decisions

Every choice others should know about, one numbered file each, from [`TEMPLATE.md`](TEMPLATE.md). Old decisions are never edited away; they are superseded. The table below is generated.

<!-- index -->

| Title | status | date |
|---|---|---|
| [Split the work by pipeline stage, plus a RAG-vs-MeMo experiment](0001-split-by-pipeline-stage.md) | Accepted | 2026-11-30 |
| [Bernard takes data as he proposed; the other slots were drawn at random](0002-owners.md) | Accepted | 2026-11-30 |
| [The day-1 contract between stages](0003-day-1-contract.md) | Accepted | 2026-11-30 |
| [A lighter workflow than Prosit 3, so everyone uses it](0004-workflow.md) | Accepted | 2026-11-30 |
| [Data sources, licences and what never goes in the repo](0005-data-sources-and-licences.md) | Accepted | 2026-11-30 |
| [Kaggle for GPU work, no laptop training, cost stated before every run](0006-compute-and-api-cost.md) | Accepted | 2026-11-30 |
| [Keep "What Did My MP Say?" at full scope; final project due Sunday 13 December](0007-keep-mp-app-full-scope.md) | Accepted | 2026-12-04 |
| [Host the app on one new Google Cloud VM, as Prosit 2 did](0008-host-on-one-gcp-vm.md) | Superseded by 0020 | 2026-12-05 |
| [Joseph takes R and M so nobody waits on anybody; MeMo stays](0009-work-split-after-prosit-3.md) | Accepted | 2026-12-06 |
| [Promise tracking is in scope, as evidence only, with cached live news checks](0010-promise-tracking-in-scope.md) | Accepted | 2026-12-06 |
| [Michael takes the hands-on work; Bernard and Alice keep only report writing](0011-work-split-dec8.md) | Superseded by 0014 | 2026-12-08 |
| [The app searches with stemmed BM25 reranked by MiniLM](0012-app-search-bm25-stem-minilm.md) | Accepted | 2026-12-09 |
| [A smaller, zero-shot stance and topics stage, built by Joseph](0013-zero-shot-stance-and-topics.md) | Accepted | 2026-12-10 |
| [Eric takes the report sections from Bernard and Alice; Joseph takes the Hansard PDFs](0014-work-split-dec10.md) | Superseded by 0016 | 2026-12-10 |
| [Add the Daily Report PDFs since July 2024, and move the VM to e2-standard-2](0015-daily-reports-and-bigger-vm.md) | Accepted | 2026-12-10 |
| [Deadline moves to 18 Dec; each member owns one extension, Joseph finishes the rest](0016-extensions-for-each-member.md) | Accepted | 2026-12-10 |
| [Check every cited claim with TypeSafe's Jev before the page shows it](0017-jev-claim-check.md) | Accepted | 2026-12-11 |
| [Translate Twi questions and answers with Claude Opus](0018-twi-translator-opus.md) | Accepted | 2026-12-17 |
| [Run the voice model with faster-whisper in int8 on the server](0019-voice-faster-whisper-int8.md) | Accepted | 2026-12-18 |
| [Move the app from the Google Cloud VM to the class Coolify server](0020-move-to-the-class-coolify-server.md) | Accepted | 2026-12-19 |
