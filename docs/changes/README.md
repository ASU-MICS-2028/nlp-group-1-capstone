# Changes

One file per merged PR: what changed, who did it, the issue, and **how AI was used**. Generated from the PR's own text by `python3 scripts/pr_to_change.py <PR#>`, so nobody writes it twice. Named `<issue#>-<slug>.md`. The table below is generated.

<!-- index -->

| Title | owner | issue | ai-use |
|---|---|---|---|
| [Repo setup: guards, indexes, workflow, skills, decisions 0001-0006](1-repo-setup.md) | Joseph Etse (lead), with Claude Code | #1 | Claude Code ported the Prosit 3 scaffold and wrote the new scripts, templates and decisions from Joseph's approved design; Joseph reviews the PR |
| [M: MeMo reading note (check Table 2) and plan: subset, model size, GPU cost](10-memo-plan.md) | Joseph Etse | #10 | A Claude agent did the work in its own worktree; Joseph reviewed the result. |
| [RAG vs MeMo: subset, QA, training, comparison (#11)](11-memo.md) | Joseph Etse (slot M, decision 0009). | #11 | Claude (an agent, then the main session) built and ran the whole experiment. |
| [Cited answers (slot G) with Claude](12-cited-answers.md) | Joseph Etse | #12 | Claude wrote the client, the answer writer, its tests and the eval; Joseph chose Claude and set the US$100 ceiling. |
| [MP lists for the 4th-9th Parliaments](17-older-mp-lists.md) | Joseph Etse | #17 | Claude wrote the parser changes, the cross-Parliament matching, the tests and the learning note; Joseph reviewed the results. |
| [find_mp(place): place → constituency → MP](18-find-mp.md) | Joseph Etse | #18 | Claude wrote the place builder, the lookup, the tests and the labelled list, and ran the score; Joseph checks the labels. |
| [Places test set: sourced labels and harder places](18-places-labels-verified.md) | Joseph Etse | #39 | A Claude research agent checked the labels on the web and suggested places; Claude applied them and ran the score. |
| [First working app: place → MP → speeches, and the VM setup script](19-streamlit-app.md) | Joseph Etse | #37 | Claude wrote the page, the service layer, tests, the smoke run and the deploy script; Joseph chose the hosting approach (as in Prosit 2). |
| [Knowledge folder: Prosit 3 subset, final project brief, lectures 13-14](2-knowledge.md) | Joseph Etse (lead), with Claude Code | #2 | Claude Code copied and trimmed the Prosit 3 notes and summarised the brief and Lectures 13-14; Joseph reviews the PR |
| [Report: problem, literature review and ethics drafts](20-report-sections.md) | Joseph Etse (sections moved to him by decision 0016). Claude drafted and verified the sources. | #20 | Claude Code drafted the three sections and a subagent verified every reference on the web. |
| [Promise tracking: pledges, Parliament follow-ups, cached news checks (#25)](25-promise-tracking.md) | Joseph Etse (slot P). | #25 | Claude (Opus 5.5 in Claude Code) built the promise pipeline; Haiku/Sonnet/Opus 5.5 run inside it. |
| [Day-1 contract: contracts.py, 9th Parliament MP list, topics, question file](3-day1-contract.md) | Joseph Etse (lead), with Claude Code | #3 | Claude Code wrote the contract module, the MP-list builder and their tests from the approved design; Joseph reviews the PR and the topic list |
| [Daily Report PDFs since July 2024 (#32)](32-hansard-pdfs.md) | Joseph Etse: chose to download all 214 PDFs by hand (robots.txt disallows automated download) and did the download; resized the VM. Claude wrote the parser and measured it. | #32 | Claude Code wrote the Daily Report parser, its tests, the run record and decision 0015. |
| [App: name Daily Report sources as such](32-source-line.md) | Joseph Etse (asked for the live check). Claude spotted it on the live site and fixed it. | #32 | Claude Code spotted the wrong source label on the live site and changed one line. |
| [BM25 baseline search() over the utterance table](34-bm25-baseline.md) | Joseph Etse (standing in for Michael while he finishes Prosit 3; Michael owns slot R) | #34 | Claude wrote the BM25 module, tests and timing script and ran them; Joseph reviewed the sample results. |
| [Old constituency names in find_mp](39-old-seat-names.md) | Joseph Etse | #41 | A Claude research agent sourced the renames; Claude wrote the code, test and rescore. |
| [Lecture 15: instructor's answer, new deadline (13 Dec), keep full scope](4-lecture-15-and-deadline.md) | Joseph Etse | #4 | Claude found the answer in the Lecture 15 recording, wrote the summary and drafted decision 0007; Joseph chose full scope. |
| [Town gazetteer (GeoNames) for find_mp](43-town-gazetteer.md) | Joseph Etse | #43 | A Claude research agent sourced the district splits from Wikipedia district pages; Claude wrote the code, tests and rescore. |
| [Drop the per-PR viva check](46-drop-the-per-pr-viva-check.md) | Joseph Etse | #46 | Claude removed the two lines at Joseph's request. |
| [Live on one GCP VM; chunked corpus download](47-live-on-one-gcp-vm-chunked-corpus-download.md) | Joseph Etse | #47 | Claude created the VM, ran the setup and fixed the downloader; Joseph chose a new VM in the Prosit 2 project. |
| [API ceiling: US$100 total (decision 0006)](49-api-ceiling-us-100-total-decision-0006.md) | Joseph Etse | #49 | Claude wrote Joseph's ceiling into the decision. |
| [Daily US$2 cap for the live app](52-daily-us-2-cap-for-the-live-app.md) | Joseph Etse | #52 | Claude wrote the cap and its tests; Joseph set it at US$2 a day. |
| [Decision 0009: work split after Prosit 3](54-decision-0009-work-split-after-prosit-3.md) | Joseph Etse | #54 | Claude proposed the reshuffle; Joseph chose to take R and M and keep MeMo. |
| [Remove worktree links committed by mistake](58-remove-worktree-links-committed-by-mistake.md) | Joseph Etse | #58 | Claude made the mistake and this fix. |
| [Corpus loader and speaker → MP linker (2005–2024)](6-corpus-loader.md) | Joseph Etse (standing in for Bernard while he finishes Prosit 3; Bernard owns slot D and can take over the linker) | #6 | Claude wrote the download script, linker, builder and tests, ran the build and the measurements; Joseph reviewed the spot check. |
| [Decision 0011: work split from 8 Dec](62-work-split-dec8.md) | Joseph Etse. | #63 | Claude proposed the split from the open issues. |
| [#66 App search: stemmed BM25 + MiniLM reranker](66-app-reranker.md) | Joseph (lead), with Claude. | #66 | Claude wrote the change, the test and the decision record; Joseph chose the option. |
| [#68 News-check sample on 20 pledges; fix checks that never searched](68-news-sample.md) | Joseph (lead), with Claude. | #68 | Claude ran the sample, found and fixed the failure, and wrote the run record. |
| [#70 Report outline and Solution and Evaluation draft](70-report-solution.md) | Joseph (lead), with Claude. | #70 | Claude drafted the section from the saved run records; Joseph reviews before assembly. |
| [Stance knows who was in government on the speech's date](72-stance-knows-the-government.md) | Joseph Etse (asked for the live check). Claude found the mislabel and made the fix. | #72 | Claude Code found the mislabel on the live site, added the date to the stance prompt, and re-ran the stance eval. |
| [#72 Zero-shot stance and topics (smaller C stage)](72-stance-topics.md) | Joseph (lead), with Claude. | #72 | Claude built and evaluated the stage; Joseph chose to build the smaller version on 9 Dec. |
| [team.md: say who built slots D and G](74-team-md-say-who-built-slots-d-and-g.md) | Joseph Etse. | #74 | Claude Code checked the change files and PR authors and reworded two rows. |
| [#74 Work split 10 Dec (decision 0014)](74-work-split-dec10.md) | Joseph (lead), with Claude. | #74 | Claude drafted the decision from Joseph's instruction. |
| [Person check of the machine labels (#7, #13, #62)](79-person-checks.md) | Joseph Etse: every final label on disagreeing rows. Claude: sheets, scripts, pre-fill, Jev runs, scoring and write-up. | #7 | Opus 5.5 / Haiku 5.5 pre-filled labels; Jev (jev-1.14.0) gave a second opinion; Claude Code wrote the scripts and records. A person made every decision where the two models disagreed. |
| [Retrieval: BM25, stemming, dense, hybrid, rerankers compared (#8)](8-retrieval.md) | Joseph Etse (slot R). | #8 | Claude (an agent, then the main session) wrote the scorer, the retrieval code and the GPU job, and ran both halves. |
| [Decision 0016: one extension per member, deadline 18 Dec](85-extensions-split.md) | Joseph Etse (chose the extensions and the split). Claude drafted the options, issues and protocol. | #85 | Claude Code proposed extension options, drafted issues #80–#84, decision 0016 and the study protocol. |
| [Promises from the Daily Reports (2024–26)](87-promises-daily-reports.md) | Joseph Etse (asked for it). Claude made the change and ran it. | #87 | Claude Code extended the promise pipeline to the Daily Reports and ran the four batch steps. |
| [R eval set: ~100 labelled questions in eval/questions.csv](9-question-set.md) | Joseph Etse | #9 | A Claude agent did the work in its own worktree; Joseph reviewed the result. |
| [Jev checks every cited claim before the page shows it](91-jev-claim-check.md) | Joseph Etse asked for Jev in the app and accepted the measurement. Claude wrote the code, tests and evaluation. | #91 | Claude Code wrote the module, tests and records; Jev is the model being added; the eval ran about 190 Jev calls (a few cents). |
