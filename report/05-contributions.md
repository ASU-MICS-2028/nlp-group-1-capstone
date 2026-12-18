# 5. Team Members' Contributions

Each piece of work has a change record in `docs/changes/`, written from its pull request, saying who did the work and how AI was used. Joseph built the core pipeline by 10 December; each other member then took one extension (decision 0016).

| Member | Contribution |
|------|------------------------|
| Joseph Delali Kodzo Etse | Lead and setup; MP lists, place → MP lookup and the app; the Daily Report parser and speaker linking; retrieval and its test set; cited answers and the Jev claim check; RAG vs MeMo; stance and topics; promise tracking; the person checks of all machine labels; deployment; running the fairness audit (#82); recording and running the voice test (#80); the report and slides. |
| Michael Boadi | Voice input in the app with the Prosit 3 Whisper model (#111); ran two user-study sessions (#84). |
| Alice Kara-Acquah | Asking and answering in Twi (#81): wrote and corrected the 30 Twi test questions, ran the translator comparison, rated all 60 Twi answers and found the drift to Akuapem; ran two user-study sessions (#84). |
| Bernard Marfo | Fairness audit by region, party and gender (#82), completed by the team on 17 Dec; ran a user-study session (#84); spotted the topic-chart card problem fixed in #107. |
| Eric Sunu | A small stance model (#83): built the 1,980-speech training set, trained DeBERTa-v3-base on Modal and tested what it reads. |

AI use: Claude Code (Anthropic) wrote most of the code under a member's direction, and each change record says what it did; Claude models and TypeSafe's Jev are also components of the system, as described in Section 3.
