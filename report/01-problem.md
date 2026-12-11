# 1. Problem Identification

## 1.1 The problem

Ghanaians elect 276 Members of Parliament, but most cannot easily find out what their own MP has said on their behalf. In Afrobarometer's 2022 survey of 2,400 adults, 85% said their MP "never" or only "sometimes" listens to what people have to say, and 71% gave MPs a failing grade (Afrobarometer, 2022). Across five survey rounds from 2014 to 2024, only 13–16% of Ghanaians contacted their MP in the past year (Owusu, 2026).

The record exists. Parliament publishes a Daily Report (Hansard) for every sitting, and the Right to Information Act, 2019 (Act 989) gives every person a right to information held by public institutions "without giving a reason". In practice the record is hard to use. Each sitting is a separate two-column PDF, a median of 79 pages and up to 448; there are 214 of them for September 2024 to November 2026 alone. A citizen asking "what has my MP said about our roads?" would need to know which constituency their town is in, who represented it in which years, and then read thousands of pages in which the MP appears under several names ("Mr Haruna Iddrisu", "Mr Iddrisu", "Minority Leader (Mr Haruna Iddrisu)").

Parliamentary monitoring organisations exist to close this gap, but 63% of those surveyed reported difficulty getting parliamentary information (Mandelbaum, 2011). Nothing lets a Ghanaian ask, in everyday words, what their MP said about a topic, and check the answer against the record.

## 1.2 What we set out to build

*What Did My MP Say?* answers one question: **"What has my MP said in Parliament about X?"** A visitor types a town and a topic. The app finds the constituency and its MP, retrieves that MP's speeches from 2005 to 2026, and writes a short answer in which **every claim cites a dated speech** the visitor can open. It also shows where each speech stands on the government's handling of the topic, and the concrete pledges the MP made in the House, with later evidence on each. The design rule is that the citizen should never have to trust the machine: every statement points to the words the MP actually said.

## 1.3 Why it is technically hard

- **Noisy data.** The 2005–2024 text lost its digits and many spaces in PDF extraction ("I willensure"); the 2024–2026 PDFs have running headers and speaker headings that wrap across lines.
- **Who said it.** Hansard prints a speaker's name, not a person. Linking about 400,000 speeches to the right MP across six Parliaments with repeated surnames must prefer "unknown" to a wrong MP, because a misattributed quote harms a real person.
- **Where people live, and what they ask.** Citizens know their town, not their constituency, and ask short, informal questions ("galamsey") of long speeches.
- **Answers that do not invent.** Language models produce fluent text their sources do not support (Ji et al., 2023). For a political record that is unacceptable, so every claim must be grounded in, and checked against, a retrieved speech (Gao et al., 2023).
- **Stance depends on who governs.** "This government failed on galamsey" backs or attacks the government depending on the year and the speaker: power changed hands in 2009, 2017 and 2025.

## 1.4 Why it matters in Africa

Ghana's legal right to information is in place; what is missing is a way to use it at the scale of a whole Parliament, in the languages people speak (Azunre et al., 2021b). The same pipeline applies to any parliament that publishes PDF records, which covers most of the continent.
