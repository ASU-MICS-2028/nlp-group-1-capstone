# 1. Problem Identification

## 1.1 The problem

Ghanaians elect 276 Members of Parliament, but most cannot easily find out what their own MP has said on their behalf. In Afrobarometer's 2022 survey of 2,400 adults, 85% said their MP "never" or only "sometimes" listens to what people have to say, and 71% gave MPs a failing grade (Afrobarometer, 2022). Across five survey rounds from 2014 to 2024, only 13–16% of Ghanaians contacted their MP in the past year (Owusu, 2026).

The record exists: Parliament publishes a Daily Report (Hansard) for every sitting, and the Right to Information Act, 2019 (Act 989) gives every person a right to it. But each sitting is a separate two-column PDF, a median of 79 pages; there are 214 for September 2024 to November 2026 alone. A citizen asking "what has my MP said about our roads?" would need to know their constituency, who held it in which years, and then read thousands of pages in which the MP appears under several names ("Mr Haruna Iddrisu", "Minority Leader (Mr Haruna Iddrisu)").

Even parliamentary monitoring organisations report difficulty getting parliamentary information (63% of those surveyed; Mandelbaum, 2011).

## 1.2 What we set out to build

*What Did My MP Say?* answers one question: **"What has my MP said in Parliament about X?"** A visitor types a town and a topic. The app finds the constituency and its MP, retrieves that MP's speeches from 2005 to 2026, and writes a short answer in which **every claim cites a dated speech** the visitor can open. It also shows each speech's stance on the government's handling of the topic, and the MP's pledges in the House with later evidence. The design rule: the citizen never has to trust the machine, because every statement points to the MP's own words.

## 1.3 Why it is technically hard

- **Noisy data.** The 2005–2024 text lost its digits and many spaces in PDF extraction ("I willensure").
- **Who said it.** Hansard prints a name, not a person. Linking about 400,000 speeches across six Parliaments with repeated surnames must prefer "unknown" to a wrong MP, because a misattributed quote harms a real person.
- **Where people live, and what they ask.** Citizens know their town, not their constituency, and ask short questions ("galamsey") of long speeches.
- **Answers that do not invent.** Language models produce fluent text their sources do not support (Ji et al., 2023), so every claim must be grounded in, and checked against, a retrieved speech (Gao et al., 2023).
- **Stance depends on who governs.** "This government failed on galamsey" backs or attacks the government depending on the year and the speaker: power changed hands in 2009, 2017 and 2025.

## 1.4 Why it matters in Africa

Ghana's legal right to information is in place; what is missing is a way to use it at the scale of a whole Parliament, in the languages people speak (Azunre et al., 2021b). The same pipeline applies to any parliament that publishes PDF records, which covers most of the continent.
