<p align="center">
  <img src="docs/media/hero.gif" width="300" alt="A stack of Hansard Daily Reports settles on a table and a red seal is stamped on the top sheet">
</p>

<h1 align="center">What did my MP say?</h1>

<p align="center">Ask what your own MP has said in Ghana's Parliament, and get a short answer in which every point cites a dated speech.</p>

<p align="center">NLP Group 1 · ICS554 Natural Language Processing · Ashesi University · December 2026</p>

<p align="center">
  <a href="https://nlp1-mp.asumics.online">Live app</a> ·
  <a href="#reproduce-it">Reproduce</a> ·
  <a href="#how-the-pieces-fit-together">How it fits together</a> ·
  <a href="#the-team">The team</a> ·
  <a href="report/report.md">Report</a>
</p>

## The problem in one paragraph

Ghanaians elect 276 MPs, but most cannot find out what their own MP has said on their behalf. The record is public: Parliament prints a Daily Report (Hansard) for every sitting, and the Right to Information Act gives everyone a right to it. But each sitting is a separate two-column PDF, a median of 79 pages, and one MP turns up under several names. **A voter types a town and a question ("what has my MP said about our roads?"); the app finds the constituency and its MP, searches that MP's speeches from 2005 to 2026, and writes a short answer in which every claim cites a speech the voter can open.** It also shows where each speech stands on the government and the MP's pledges in the House. You can ask by voice or in Twi.

Status: finished on 18 December 2026. There was no presentation (#24 was closed). The live app still runs at https://nlp1-mp.asumics.online, capped at US$2 a day. Six people tried the live app in a user study on 18 December (#84).

## Why this matters

<p align="center">
  <img src="docs/media/record.gif" width="820" alt="Three panels: 214 PDFs, Daily Reports for September 2024 to November 2026 alone, median 79 pages each, up to 448; 85% of Ghanaians say their MP never or only sometimes listens (Afrobarometer 2022, 2,400 adults); 3 names for one man: Mr Haruna Iddrisu, Mr Iddrisu, Minority Leader (Mr Haruna Iddrisu)">
</p>

In Afrobarometer's 2022 survey of 2,400 adults, 85% said their MP never or only sometimes listens, and across 2014 to 2024 only 13 to 16% of Ghanaians contacted their MP in a year ([report, section 1](report/01-problem.md)). The two mistakes are not equal: an answer that says "no speech found" costs a voter a search, but **a quote pinned on the wrong MP, or a claim the MP never made, harms a real person**. So the linker says "unknown" rather than guess, and every claim must cite a speech that a second model has checked.

## At a glance

| | |
|---|---|
| Data | 346,173 speeches from 1,583 sittings, 2005 to July 2024 ([PoliticalDebatesCorpus](https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN), CC BY-NC-ND 4.0), plus 56,135 speeches we parsed from 214 Daily Report PDFs, September 2024 to November 2026 ([d-hansard](eval/results/d-hansard/run.md)) |
| Who said it | a printed name is linked to an MP only when exactly one MP fits: 83.0% of named-member speeches in the corpus and 88.9% in the Daily Reports ([d-corpus-linking](eval/results/d-corpus-linking/run.md)) |
| Input | a town and a question, typed or spoken, in English or Twi |
| Search | stemmed BM25 over that MP's speeches (top 50), reranked by a MiniLM cross-encoder down to 8 |
| Answer | Claude Opus 5.5 writes claims that must each cite a retrieved speech; TypeSafe's Jev reads each claim against its speech and removes the ones it does not back |
| Test sets | 103 questions about 26 MPs for search; 13 for cited answers; 22 for RAG against MeMo; 120 speeches for stance; 48 places; 30 recorded voice questions; 30 Twi questions |
| Headline result | search nDCG@10 **0.597** against 0.426 for plain BM25 ([r-retrieval](eval/results/r-retrieval/run.md)); a person judged **61 of 63** cited claims supported and 2 partly ([j-jev-check](eval/results/j-jev-check/run.md)) |
| Real-world check | the live news check found news for 18 of 20 pledges ([p-news](eval/results/p-news/run.md)); six people tried the live site: usability 76, trust in the summary 4.4 of 5, but 3 of 5 could not tell if the speech backed it ([u-user-study](eval/results/u-user-study/run.md)) |

## How the pieces fit together

```mermaid
flowchart LR
    corpus["PoliticalDebatesCorpus<br/>346,173 speeches, 2005 to Jul 2024"] --> link
    pdfs["214 Daily Report PDFs<br/>Sep 2024 to Nov 2026"] --> parse["Our parser<br/>56,135 speeches"] --> link
    link["Speaker → MP linker<br/>one MP fits, or unknown"] --> index["Stemmed BM25 index"]
    ask["Town + question<br/>typed, spoken or in Twi"] --> place["Place → MP<br/>seat names, old names, GeoNames towns"]
    ask -->|"voice"| whisper["Whisper-small from Prosit 3<br/>faster-whisper int8"]
    ask -->|"Twi"| totwi["Opus: Twi → English"]
    whisper --> search
    totwi --> search
    place --> search
    index --> search["That MP's top 50<br/>→ MiniLM reranker → 8"]
    search --> write["Opus writes cited claims"] --> jev["Jev checks each claim<br/>against the speech it cites"] --> page["The page"]
    search --> stance["Haiku: backs, criticises<br/>or no side, told who governs"] --> page
    link --> pledges["Pledges: Haiku finds, Sonnet re-checks<br/>later speeches, news on request"] --> page

    classDef src fill:#EADFC8,stroke:#C9BFA8,color:#1C2541
    classDef step fill:#F4EEDF,stroke:#1C2541,color:#1C2541
    classDef check fill:#F4EEDF,stroke:#B23A2E,stroke-width:2px,color:#B23A2E
    classDef out fill:#1C2541,stroke:#1C2541,color:#F4EEDF
    class corpus,pdfs,ask src
    class parse,index,place,whisper,totwi,search,write,stance,pledges step
    class link,jev check
    class page out
```

<p align="center">
  <img src="docs/media/haystack.gif" width="680" alt="402,308 speeches in Hansard, 2005 to 2026; 5,213 by Haruna Iddrisu, Tamale South; 15 found by BM25 for galamsey; 8 kept by the reranker, shown as eight dated cards from 2017 to 2025">
</p>

Every number in this README and in the report comes from a saved run in [`eval/results/`](eval/results/README.md): one folder per run, holding the predictions, `scores.json`, the logs and a `run.md` with the command, data, settings and cost. A test set or a scorer is never changed in the same pull request as the thing it measures. The corpus and the parsed Daily Reports are never committed (licence), so the runs keep speech IDs and counts, and the scripts rebuild the rest.

## How the team split the work

```mermaid
flowchart LR
    subgraph J1["Joseph Delali Kodzo Etse: lead, slots A, R, M and D"]
        j1["#3 day-1 contract · #6 corpus linker<br/>#32 Daily Reports · #8 search · #9 question set<br/>#11 RAG vs MeMo · #12 cited answers · #91 Jev<br/>#72 stance · #25 promises · #18 place → MP<br/>#37 the app · #7 #13 #62 person checks"]
    end
    subgraph M["Michael Boadi: V, voice"]
        m1["#111 voice input in the app"]
    end
    subgraph A["Alice Kara-Acquah: T, Twi"]
        a1["#81 30 Twi questions,<br/>translator comparison, ratings"]
    end
    subgraph E["Eric Elikplim Sunu: C, stance"]
        e1["#83 small stance model,<br/>DeBERTa-v3-base on 1,980 Haiku labels"]
    end
    subgraph B["Bernard Adjei Marfo: F, fairness"]
        b1["#82 fairness audit<br/>#107 chart card problem"]
    end
    subgraph J2["Joseph Delali Kodzo Etse: finishing, from 17 Dec"]
        j2["#80 voice test and int8<br/>#119 page in Twi<br/>#23 report"]
    end
    j1 -->|"the app page"| m1
    j1 -->|"the app's answers"| a1
    j1 -->|"120-speech stance test set"| e1
    j1 -->|"linked speeches"| b1
    m1 -->|"voice box → 30-clip test"| j2
    a1 -->|"scores → Opus in the app"| j2
    e1 -->|"0.697 → report"| j2
    b1 -->|"audit completed by the team, 17 Dec"| j2

    classDef jo fill:#F4EEDF,stroke:#1C2541,stroke-width:2px,color:#1C2541
    classDef mi fill:#F4EEDF,stroke:#B23A2E,stroke-width:2px,color:#1C2541
    classDef al fill:#F4EEDF,stroke:#8A6D3B,stroke-width:2px,color:#1C2541
    classDef er fill:#F4EEDF,stroke:#3F6E5A,stroke-width:2px,color:#1C2541
    classDef be fill:#F4EEDF,stroke:#6B4C7A,stroke-width:2px,color:#1C2541
    class j1,j2 jo
    class m1 mi
    class a1 al
    class e1 er
    class b1 be
    style J1 fill:#EADFC8,stroke:#C9BFA8,color:#1C2541
    style J2 fill:#EADFC8,stroke:#C9BFA8,color:#1C2541
    style M fill:#EADFC8,stroke:#B23A2E,color:#1C2541
    style A fill:#EADFC8,stroke:#8A6D3B,color:#1C2541
    style E fill:#EADFC8,stroke:#3F6E5A,color:#1C2541
    style B fill:#EADFC8,stroke:#6B4C7A,color:#1C2541
```

Bernard took data, as he proposed; the other slots were drawn at random ([decision 0002](docs/decisions/0002-owners.md)). From 6 December Joseph held search and MeMo so nobody waited on anybody ([0009](docs/decisions/0009-work-split-after-prosit-3.md)). On 10 December the deadline moved to 18 December and each other member took one extension: voice, Twi, the small stance model and the fairness audit, with all four sharing the user study ([0016](docs/decisions/0016-extensions-for-each-member.md)). Every piece of work has a change record, written from its pull request, in [`docs/changes/`](docs/changes/README.md) saying who did the work and how AI was used; handovers are written there and in the decisions.

## The team

<table>
  <tr>
    <td align="center" width="140"><img src="https://github.com/josetseph.png?size=120" width="96" alt="Joseph's GitHub avatar"><br><a href="https://github.com/josetseph"><b>Joseph Delali Kodzo Etse</b></a></td>
    <td>Lead. Set up the repo and the day-1 contract, then built the MP lists, place → MP lookup and the app, the Daily Report parser and speaker linking, search and its test set, cited answers and the Jev check, RAG against MeMo, stance and topics, promise tracking, the person checks of the machine labels and the deployment. Ran the fairness audit and the voice test, and wrote the report and slides. <a href="report/05-contributions.md">Statement</a></td>
  </tr>
  <tr>
    <td align="center"><img src="https://github.com/1realMicheal.png?size=120" width="96" alt="Michael's GitHub avatar"><br><a href="https://github.com/1realMicheal"><b>Michael Boadi</b></a></td>
    <td>Voice input in the app with the Prosit 3 Whisper model: the microphone box, Whisper on the CPU with the Prosit 3 decoding settings, and a transcript you can edit before you search. <a href="https://github.com/ASU-MICS-2028/nlp-group-1-capstone/pull/111">Statement (PR #111)</a></td>
  </tr>
  <tr>
    <td align="center"><img src="https://github.com/thealiceiris.png?size=120" width="96" alt="Alice's GitHub avatar"><br><a href="https://github.com/thealiceiris"><b>Alice Kara-Acquah</b></a></td>
    <td>Asking and answering in Twi: wrote and corrected the 30 Twi test questions, ran the translator comparison, rated all 60 Twi answers, and found the drift to Akuapem forms. <a href="docs/changes/81-twi.md">Statement</a> · <a href="docs/changes/81-twi-ratings.md">ratings</a></td>
  </tr>
  <tr>
    <td align="center"><img src="https://github.com/adjeibernardmarfo.png?size=120" width="96" alt="Bernard's GitHub avatar"><br><a href="https://github.com/adjeibernardmarfo"><b>Bernard Adjei Marfo</b></a></td>
    <td>Owned the fairness audit by region, party and gender (#82), which the team completed on 17 December so its numbers could go in the report. Spotted the topic-chart card problem fixed in #107. <a href="docs/changes/107-chart-card-labels.md">Change record</a> · <a href="https://github.com/ASU-MICS-2028/nlp-group-1-capstone/issues/82">#82</a></td>
  </tr>
  <tr>
    <td align="center"><img src="https://github.com/ElikplimSunu.png?size=120" width="96" alt="Eric's GitHub avatar"><br><a href="https://github.com/ElikplimSunu"><b>Eric Elikplim Sunu</b></a></td>
    <td>A small stance model that needs no API: set the task, arranged the key, data and Modal account, and approved each spend for a DeBERTa-v3-base trained on 1,980 speeches labelled by Haiku. <a href="docs/changes/83-small-stance-model.md">Statement</a></td>
  </tr>
</table>

## Trust in the data

<p align="center">
  <img src="docs/media/link.gif" width="720" alt="Mr Haruna Iddrisu, Mr Iddrisu and Minority Leader (Mr Haruna Iddrisu) all link to haruna-iddrisu; Dr Prempeh links to unknown. We link a name only when exactly one MP fits that day's Parliament.">
</p>

Hansard prints a name, not a person. We match each printed name against the MP lists of the 4th to 9th Parliaments and link it only when exactly one MP fits; otherwise it stays "unknown". **A person checked 100 random links and all 97 that could be judged named the right MP** ([d-link-check](eval/results/d-link-check/scores.json), [j-jev-check](eval/results/j-jev-check/run.md)). The price is recall: about a sixth of named-member speeches stay unlinked, mostly surnames shared by two sitting MPs.

Most other labels were drafted by a model, so we checked them. On the search test set Haiku judged all 6,387 candidate speeches and a person agreed with it on 43 of 50 random pairs ([r-question-set](eval/results/r-question-set/run.md)). For the answer check, Claude and Jev both labelled every row and a team member decided all 55 disagreements. Two caveats about what the targets mean: a "relevant" speech is one Haiku judged relevant, and a stance label is measured against Opus, a stronger model from the same company, not against people.

## Results

<p align="center">
  <img src="docs/media/retrieval.gif" width="720" alt="nDCG@10 bars: BM25 0.426, BM25 + stemming 0.446, dense bge-base 0.558, hybrid 0.618, BM25 + stemming then reranker (the app) 0.597, hybrid then reranker 0.641; the app's choice is +0.151 over stemmed BM25">
</p>

Search, on 93 answerable questions, every search filtered to the MP as in the app ([r-retrieval](eval/results/r-retrieval/run.md)):

| Method | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 | 0.426 | 0.210 |
| BM25 + stemming | 0.446 | 0.227 |
| Dense bge-base | 0.558 | 0.299 |
| Hybrid: BM25 + bge-base, reciprocal rank fusion | 0.618 | 0.328 |
| **BM25 + stemming → MiniLM reranker (the app)** | **0.597** | 0.314 |
| Hybrid → MiniLM reranker | 0.641 | 0.346 |

The reranker beats stemmed BM25 on 71 questions and loses on 16 (sign test, p = 2×10⁻⁹). Hybrid with the reranker is best, but it needs every speech embedded and a 0.5 to 1 GB vector index on what was then a 4 GB server (8 GB since [decision 0015](docs/decisions/0015-daily-reports-and-bigger-vm.md)), so the app uses the reranker over stemmed BM25 ([decision 0012](docs/decisions/0012-app-search-bm25-stem-minilm.md)).

<p align="center">
  <img src="docs/media/thread.gif" width="720" alt="Haruna Iddrisu on roads in Tamale: claim 1 is shown with a speech found for a different question, Jev says it says nothing, and the claim is struck out; claim 2, the Tamale interchange project had progressed, is supported by Hansard of 30 Jul 2019. In the test, all 63 claims were shown with a wrong speech: Jev removed 62.">
</p>

Cited answers, 13 questions ([g-cited-answers](eval/results/g-cited-answers/run.md), [j-jev-check](eval/results/j-jev-check/run.md)): all 63 claims cite a speech the writer was given, a person judged 61 supported and 2 partly, and all 3 off-topic questions were refused. The live Jev check dropped none of the 63 claims when shown the speech each cites, 62 when shown a speech from a different question, and 60 when shown a different speech on the same question.

<p align="center">
  <img src="docs/media/memo.gif" width="720" alt="Claims a speech supports: MeMo 0xN 2%, MeMo 1xN 3%, RAG 0xN 82%, RAG 1xN 75%, RAG 1xN filtered to the MP (the app) 79%">
</p>

RAG against MeMo ("Memory as a Model"), 22 questions about 5 MPs ([m-rag-vs-memo](eval/results/m-rag-vs-memo/run.md)). MeMo answers from Qwen2.5-1.5B with a LoRA adapter trained on question and answer pairs Haiku wrote from the MPs' speeches; both systems use the same Opus writer, so they differ only in where the knowledge comes from.

| System | Correct or partly (of 22) | Claims a speech supports |
|---|---|---|
| MeMo 0xN / 1xN | 5 / 4 | 2% / 3% |
| RAG 0xN / 1xN | 11 / 10 | 82% / 75% |
| RAG 1xN, filtered to the MP (as the app) | 16 | 79% |

<p align="center">
  <img src="docs/media/stance.gif" width="820" alt="120 test speeches, 2005 to March 2024, plotted by date as backs the government, takes no side or criticises the government, over bands for NPP in office, NDC in office, NPP in office, NDC in office. The model is told who governs on the speech's date, and who is speaking.">
</p>

Stance, 120 speeches labelled by Opus ([c-stance](eval/results/c-stance/run.md)): Haiku zero-shot reaches macro-F1 0.818, zero-shot DeBERTa-v3-large NLI 0.523, and always answering "neutral" 0.154. Telling Haiku the date and the party in power lifted it from 0.79 to 0.85 (each against that run's own Opus labels; the shipped prompt, which also gives the speaker and party, scores 0.818 on newer labels), because "this government failed" means a different party after 2009, 2017 and 2025. Eric's small model, DeBERTa-v3-base trained on 1,980 Haiku labels, reaches 0.697 with no API cost ([c-distil](eval/results/c-distil/run.md)); the app keeps Haiku; the small model could be the offline fallback but is not wired into the app.

What the numbers do not prove: the test sets are small (13 to 120 items), so differences under about 0.02 nDCG are noise, and most reference labels come from Opus, a model from the same company as most of our methods. **Our MeMo is far smaller than the paper's, so the MeMo result is a coursework-scale finding, not a refutation.**

## The real-world check

<p float="left" align="center">
  <img src="docs/media/pledges.gif" width="400" alt="226 of 229 pledges were made for the government, mostly by ministers; 3 by other MPs, circled">
  <img src="docs/media/jury.gif" width="400" alt="Eight seats, six filled; a clipboard ticks usability 76 (about 68 is average), trust 4.4 of 5, and in red: 3 of 5 could not tell if the speech backed the summary">
</p>

Promise tracking ran on the real record. Haiku picks pledges and Sonnet re-checks them: pledge precision 0.875 and recall 0.78 within the candidates, and later speeches linked to the same pledge at precision 0.89 ([p-promises](eval/results/p-promises/run.md)). The app holds 229 pledges from the corpus and 119 from the Daily Reports ([p-promises-hansard](eval/results/p-promises-hansard/run.md)). **226 of the 229 were made for the government, mostly by ministers; other MPs almost never pledge in the House.** On request the app checks the news for a pledge: it found news for 18 of 20 at US$0.07 to 0.13 each ([p-news](eval/results/p-news/run.md)). The page shows evidence only, never a verdict on whether a promise was kept ([decision 0010](docs/decisions/0010-promise-tracking-in-scope.md)).

<p align="center">
  <img src="docs/media/voice.gif" width="720" alt="Zero-shot against the Prosit 3 model: word error rate 0.265 against 0.228; MP or seat name exactly right 2 of 30 against 4 of 30; topic words right 15 of 30 against 18 of 30. On our server, median seconds a clip: 16.0 s before, 7.0 s now with faster-whisper int8.">
</p>

Voice: Joseph recorded 30 questions, each naming a 9th Parliament MP or seat, two per region except Western North, to keep 30 ([v-voice](eval/results/v-voice/run.md)). The Whisper-small we fine-tuned on African-accented speech in Prosit 3 beat zero-shot Whisper-small, but one speaker and 30 clips cannot show the gap is real. Ghanaian names fail ("Jaman North" became "German Nord"), so the MP always comes from the place box and the transcript fills a question box you can edit. Running the model with faster-whisper in int8 brought a clip from 16 s to 7.0 s on the server, at a small cost (WER 0.245, topic words right 16 of 30) ([decision 0019](docs/decisions/0019-voice-faster-whisper-int8.md)).

User study: six people (five forms, as two answered together) tried four tasks on the live site, then the System Usability Scale and three trust questions ([u-user-study](eval/results/u-user-study/run.md)). All found their MP and an answer, mostly within two minutes, and the usability score was 76 (about 68 is average). **They rated their trust in the summary 4.4 of 5, but 3 of 5 could not tell whether the speech they opened backed it, and nobody noticed the AI-check line or understood the stance dot without help.** So we turned the dot legend and the check line into boxes people can see, and the place box now reads a full sentence ("I stay at Ejisu") (#135). Six people, mostly aged 18 to 25 and found by the team, is a sign, not a measurement, and the changes have not been retested.

## Fairness and harm

<p align="center">
  <img src="docs/media/fair.gif" width="720" alt="Median linked speeches per MP, 9th Parliament: women 12, men 20; NDC 11, NPP 42. Greater Accra places found by find-MP: 12 of 20 with the town gazetteer, 6 of 20 before it.">
</p>

The audit ([f-fairness](eval/results/f-fairness/run.md)) asked who the app serves worst. In the 9th Parliament the median woman MP has 12 linked speeches against 20 for men, and the median NDC MP 11 against 42 for the NPP (28 of 187 NDC MPs have none). **Most of this is how often MPs speak, not the linker: it links 0.971 of women's speeches and 0.951 of men's.** Linking was weakest in the north in the 8th Parliament (0.83 to 0.85, against 0.93 to 0.99 in most southern regions), and find-MP finds only 12 of 20 Greater Accra places (6 of 20 before the town gazetteer); six neighbourhoods still return nothing. Only 3 test questions are about women MPs, too few to compare search quality.

<p align="center">
  <img src="docs/media/twi.gif" width="720" alt="Same top 3 and top-3 overlap with the English question: Twi as typed, no translation 0.03 and 0.24; Claude Haiku 5.5 0.27 and 0.48; Claude Opus 5.5 (the app) 0.60 and 0.78; Khaya (GhanaNLP) 0.30 and 0.53; Meta NLLB-200 600M 0.40 and 0.59">
</p>

What we changed, and how much it helped:

| Who was served badly | What we tried | Before | After | Source |
|---|---|---|---|---|
| People who type a town, not a seat | old seat names, then a GeoNames town gazetteer | right seat in the list for 62.5% of 48 places | 81.2% | [a-find-mp-verified](eval/results/a-find-mp-verified/run.md), [a-find-mp-gazetteer](eval/results/a-find-mp-gazetteer/run.md) |
| MPs whose stance flips with who governs | tell the model the date and the party in power | macro-F1 0.79 | 0.85 (on that run's labels; shipped prompt 0.818 on newer ones) | [c-stance](eval/results/c-stance/run.md) |
| Twi speakers | translate the question with Opus, and the checked answer back | same top 3 as English 0.03 | 0.60 | [t-twi](eval/results/t-twi/run.md) |

Neighbourhoods are still the gap: seven places (East Legon, Labadi, Sakumono and others) are not found, and two get only wrong seats. A native speaker rated all 60 Haiku and Opus Twi answers 5 of 5 for meaning and fluency, so the ratings do not separate the two translators, and both drift towards Akuapem forms although asked for Asante. The speeches stay in English, the language of the record. Two dedicated translators find the English question's top 3 less often than Opus: GhanaNLP's Khaya 0.30 and Meta's open NLLB-200 0.40 (600M model; 0.37 at 3.3B), both losing local words ("dumsor" became "the drummer" in Khaya, "galamsey" became "pollution" in NLLB). NLLB-600M is the best free option we tested if the app ever has to run without a paid API.

## The artefact

<p align="center">
  <img src="docs/media/app.gif" width="720" alt="The app: typing Ejisu finds Kwabena Boateng (NPP, Ejisu, MP since 2025, 32 speeches on record); tapping roads and transport gives a list of cited claims, each ending in a red speech number; the speeches below are blurred here. Switching to Twi puts the whole page, the summary and the claims in Twi.">
</p>

Live at **https://nlp1-mp.asumics.online**. Type your town (or pick your constituency from the list) and check that the card names your MP. Then type a question, speak one, or tap a topic. Read the answer as a list of points, each ending in a red number: that number is the speech it comes from, with its date, further down. A point the speech backs only in part is marked so. Next to each speech is where the speaker stands on the government, "as read by AI", which agrees with a stronger model on about 8 in 10 speeches. Under the MP card, before you ask anything, are the MP's topics over the years (rough) and a button that opens their pledges with the later evidence. Choose **Twi** at the top and the whole page, answer included, is in Twi; the speeches stay in English, with a "Read it in Twi" button. In the recording above the speeches are blurred, because the corpus licence (CC BY-NC-ND) does not allow us to share its text.

## Reproduce it

You need [uv](https://docs.astral.sh/uv/), Python 3.12 and, for the answers, an Anthropic API key.

```sh
git clone https://github.com/ASU-MICS-2028/nlp-group-1-capstone && cd nlp-group-1-capstone
uv sync
git config core.hooksPath .githooks        # the safety hook: blocks keys and data
cp .env.example .env                        # fill in LLM_API_KEY (and TYPESAFE_API_KEY for the Jev check)

uv run python -m pipeline.data.download_corpus   # the corpus, into data/ (never committed)
uv run python -m pipeline.data.build_corpus      # link speakers → data/utterances_corpus.csv
uv run python -m pipeline.retrieval.bm25         # the stemmed search index (about half a minute)
uv run pytest -q                                 # the tests
```

The first build takes about 4 minutes. Success: `pytest` passes and `data/` holds `utterances_corpus.csv` and `index/bm25/`. The Daily Report PDFs cannot be fetched by script, because Parliament's `robots.txt` disallows it: download the 214 files listed in [`eval/results/d-hansard/links.csv`](eval/results/d-hansard/links.csv) by hand into `data/hansard/pdfs/`, named `<date>.pdf`, then run `uv run python -m pipeline.data.parse_hansard` (33 s) and the BM25 step again. Team members can copy the team's `data/` from the shared Drive instead (`NLP-GROUP-1/final project/data/`).

Every result has its exact command in its `run.md`. Two examples:

```sh
uv run python eval/results/r-retrieval/score.py > eval/results/r-retrieval/scores.json   # search table above
uv run python eval/results/t-twi/run_eval.py                                              # Twi search agreement
```

## Run the artefact

Locally:

```sh
uv run streamlit run app/streamlit_app.py      # then open http://localhost:8501
```

Voice is optional. Copy the fine-tuned Prosit 3 Whisper-small checkpoint from the team Drive to the host and point `WHISPER_MODEL_DIR` at it (in `.env` or the environment); leave it unset for text only. In Twi mode the microphone sends the recording to GhanaNLP's Khaya speech API instead, when `KHAYA_API_KEY` is set:

```sh
WHISPER_MODEL_DIR=/path/to/checkpoint uv run streamlit run app/streamlit_app.py
```

### On the server

The live copy runs on the class Coolify server ([decision 0020](docs/decisions/0020-move-to-the-class-coolify-server.md)), as the app `mp-say` in the project `nlp-group-1`. Coolify builds the [`Dockerfile`](Dockerfile) from `main` and redeploys on every push. The app listens on port 8501 (`PORT` changes it), answers health checks at `/_stcore/health`, and has a 3 GB memory limit ([why](eval/results/a-coolify/run.md)).

| Variable | What it is for | Example |
|---|---|---|
| `LLM_API_KEY` | Claude: answers, stance, news checks, Twi | `sk-ant-...` |
| `TYPESAFE_JEV_API_KEY` | the Jev claim check; leave out to switch it off | `...` |
| `KHAYA_API_KEY` | Twi voice; leave out to switch it off | `...` |
| `WHISPER_MODEL_DIR` | English voice; leave out to switch it off | `/app/data/whisper` |

The speeches, index and pledges are licensed or private, so they are not in the image. They sit in a folder on the server that is mounted at `/app/data`, and must be copied again after a new build of the tables. It holds `utterances_corpus.csv`, `utterances_hansard.csv`, `index/bm25/`, `pledges.jsonl` and `followups.jsonl` in both `promises/` and `promises_hansard/`, `promises_twi.json`, `promise_checks.sqlite`, and `whisper/` (the int8 voice model, [decision 0019](docs/decisions/0019-voice-faster-whisper-int8.md)). User 1000 must own the folder, because the app writes the day's spend and the news checks there. Errors show in the app's Logs tab in Coolify.

## Where things are

| Path | What it holds |
|---|---|
| [`app/`](app/) | Place → MP, the Streamlit page, its theme, voice and the Twi page strings |
| [`pipeline/`](pipeline/) | One folder per stage: `data/`, `retrieval/`, `answer/`, `stance/`, `promises/`, `memo/` |
| [`common/`](common/) | The day-1 contract every stage uses: shared types, the MP lists, the topics |
| [`eval/`](eval/README.md) | Fixed test sets and scorers; [`eval/results/`](eval/results/README.md) holds every saved run |
| [`report/`](report/report.md) | The final report and its build script |
| [`docs/decisions/`](docs/decisions/README.md) | 20 numbered decision records |
| [`docs/changes/`](docs/changes/README.md) | A change record for each piece of work, from its pull request: who did it, how AI was used |
| [`knowledge/`](knowledge/README.md), [`learnings/`](learnings/README.md) | What the team knows, and what we found while building, one idea per file |
| [`deploy/`](deploy/) | The Modal GPU job |
| [`docs/media/`](docs/media/) | The GIFs on this page |
| [`AGENTS.md`](AGENTS.md) | The rules AI coding assistants follow in this repo |

## Limits and next steps

- The test sets are small (13 to 120 items), and most reference labels come from Opus; the person checks cover samples, not every row.
- Speeches before August 2024 have no figures, because the corpus lost its digits in PDF extraction.
- Place lookup is weakest on city neighbourhoods (Accra and Kumasi); the 8 Greater Accra misses are all neighbourhoods (6 not found, 2 given only wrong seats), so a neighbourhood list is the next fix.
- The MP list has by-elections only from the 9th Parliament on, so an earlier by-election winner shows the wrong start: Kwabena Boateng won Ejisu in April 2024 and was sworn in that May, but the app says "MP since 2025" (`scripts/build_mps.py`, `BY_ELECTIONS`). Adding the 4th to 8th Parliaments' by-elections means relinking and re-indexing, which would move the reported numbers.
- Speakers who share a surname stay unlinked (most of the 17% of named-member speeches in the corpus that are not linked). Weighing the printed constituency, date and party together, as in probabilistic record linkage (Fellegi & Sunter, 1969), could link more.
- The user study had six people and showed trust running ahead of checking; the fixes (#135) need testing with new people before anyone relies on the summaries.

## AI-use declaration

Claude Code (Anthropic, mostly Opus 5.5) wrote most of the code, scripts and write-ups under a member's direction; Codex wrote the voice integration in #111. Claude Opus, Sonnet and Haiku 5.5 and TypeSafe's Jev are also parts of the system, as described above. Every pull request records how AI was used (what it did, what the member did, how they checked it), and each note, decision and change carries an `ai-use` line. Keys, `.env`, the corpus text, the Hansard PDFs and model weights were never committed, and the app does not log visitors' questions. The project spent about US$43 of its US$100 Claude budget, under US$1 of Jev and about US$7 of GPU time on Modal ([report, section 3.4](report/03-solution-and-evaluation.md)). Each member answers for their own pull requests, and Joseph, as lead, for the whole.

<sub>Data: [PoliticalDebatesCorpus-EN](https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN) (CC BY-NC-ND 4.0, never redistributed here); Daily Reports from [parliament.gh](https://www.parliament.gh/docs?type=HS) (public record, downloaded by hand); MP lists from Wikipedia (CC BY-SA 4.0); towns from GeoNames (CC BY 4.0). Details in [decision 0005](docs/decisions/0005-data-sources-and-licences.md) and [`common/README.md`](common/README.md).</sub>
