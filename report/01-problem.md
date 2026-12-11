# 1. Problem Identification

*Draft by Joseph (with Claude), 10 Dec. Sources are in `references.md`.*

## 1.1 The problem

Ghanaians elect 276 Members of Parliament, but most cannot easily find out what their own MP has said on their behalf. In Afrobarometer's 2022 survey of 2,400 adults, 85% said their MP "never" or only "sometimes" listens to what people have to say, and 71% gave MPs a failing grade (Afrobarometer, 2022). Contact runs the other way too: across five survey rounds from 2014 to 2024, only 13–16% of Ghanaians contacted their MP in the past year (Owusu, 2026).

The record exists. Parliament publishes a Daily Report (Hansard) for every sitting, and the Right to Information Act, 2019 (Act 989) gives every person a right to information held by public institutions, "without giving a reason". In practice the record is hard to use. Each sitting is a separate two-column PDF, a median of 79 pages and up to 448; there are 214 of them for September 2024 to November 2026 alone. A citizen who wants to know "what has my MP said about our roads?" would need to know which constituency their town is in, who represented it in which years, and then read thousands of pages in which the MP is named in several ways ("Mr Haruna Iddrisu", "Mr Iddrisu", "Minority Leader (Mr Haruna Iddrisu)").

Parliamentary monitoring organisations exist to close this gap. More than 191 of them monitor over 80 parliaments, and 63% of those surveyed reported difficulty getting parliamentary information (Mandelbaum, 2011). In Ghana, Odekro publishes Hansards, bills and MP profiles. In the UK, TheyWorkForYou lets people "discover who represents you, how they've voted and what they've said in debates" (mySociety, n.d.). Nothing comparable lets a Ghanaian ask, in everyday words, what their MP said about a topic, and check the answer against the record.

## 1.2 What we set out to build

*What Did My MP Say?* answers one question: **"What has my MP said in Parliament about X?"** A visitor types a town and a topic. The app finds the constituency and its MP, retrieves that MP's speeches from 2005 to 2026, and writes a short answer in which **every claim cites a dated speech** the visitor can open. It also shows where each speech stands on the government's handling of the topic, what the MP talked about most each year, and the concrete pledges the MP made in the House, with later evidence on each.

The design rule is that the citizen should never have to trust the machine: every statement points to the words the MP actually said.

## 1.3 Why it is technically hard

- **Noisy, unstructured data.** The 2005–2024 text comes from PDF extraction that lost digits and spaces ("I willensure"), and the 2024–2026 PDFs have running headers, column numbers and speaker headings that wrap across lines.
- **Who said it.** Hansard names a speaker as printed, not as a person. Linking 400,000 speeches to the right MP, across six Parliaments with repeated surnames, must prefer "unknown" to a wrong MP, because a misattributed quote harms a real person.
- **Where people live.** Citizens know their town, not their constituency's official name.
- **Finding the right speeches.** Questions are short and informal ("galamsey", "teachers' pay"), speeches are long, and the relevant ones are a handful among an MP's thousands.
- **Answers that do not invent.** Large language models produce fluent text that is not supported by their sources (Ji et al., 2023). For a political record that is unacceptable, so every claim must be grounded in, and checked against, a retrieved speech (Gao et al., 2023).
- **Stance depends on who governs.** "This government failed on galamsey" backs or attacks the government depending on the year: power changed hands in 2009, 2017 and 2025.
- **Language.** Most Ghanaians speak a Ghanaian language at home, while Hansard and most NLP tools are English. Ghana has at least 75 local languages and, until recently, no reliable machine translation for any of them (Azunre et al., 2021b).

## 1.4 Why it matters in Africa

Accountability depends on citizens knowing what their representatives say, especially before elections. Ghana's legal right to information is in place; what is missing is a way to use it at the scale of a whole Parliament. The same problem, and the same pipeline, applies to any parliament that publishes PDF records in English, French or Portuguese, which covers most of the continent.
