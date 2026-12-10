# 4. Ethical Analysis

*Draft by Joseph (with Claude), 10 Dec. Sources are in `references.md`.*

NLP systems act on people who never chose to use them (Hovy & Spruit, 2016). Here the people most exposed are the MPs whose words we summarise, and the voters who may act on our summaries. We name the risks we found, what we did about each, and what remains.

## 4.1 Putting words in an MP's mouth

The worst error the app can make is to tell a voter that their MP said something they did not. Three stages can cause it.

- **Wrong speaker.** A speech linked to the wrong MP misattributes a real person's words. The linker therefore links only when exactly one sitting MP fits the name, and otherwise says "unknown" (decision 0003). That keeps about a sixth of named-member speeches out of reach, a recall cost we accept. Spot checks found no wrong links (60/60 in the corpus, 30/30 in the Daily Reports), and a person's check of 100 more is in `eval/results/d-link-check/`.
- **Invented claims.** Language models produce fluent, unsupported text (Ji et al., 2023; Bender et al., 2021). Every claim in an answer must cite a speech the writer was given, claims citing anything else are dropped, and the visitor can open each cited speech. In our test 58 of 63 claims were supported; the five that were not mostly added a year or a name the speech did not state. The app says plainly that the summary is written by AI and that the speeches are the record.
- **Memorised answers.** Our MeMo comparison showed a model answering from memory produced claims almost none of which a speech supported, and answered questions that have no answer in the record. This is why the live app uses retrieval with citations only.

## 4.2 Labelling political positions

Labelling a speech as backing or criticising the government is a political judgement made by a machine. Zero-shot LLM stance detection can lean on stereotypes about a speaker's group (Dubreuil et al., 2025), and we found a concrete case: without the date, the model read a 2025 NDC Finance Minister defending his government as attacking "the government", because it assumed the previous party was in power. We now give the model the date and the governing party, and report agreement with a stronger model (macro-F1 0.85), not accuracy against truth. In the app the label is described as "as read by AI", with that agreement figure, next to the speech itself.

Promise tracking carries a similar risk. A "broken promise" label could become a campaign weapon, and an MP is not the government: many pledges depend on ministries and budgets. The app therefore shows evidence only (later speeches and news reports, with links and dates) and never a "kept" or "broken" verdict (decision 0010). It also warns that no news does not mean nothing happened, because coverage of local projects is uneven.

## 4.3 Whose voices are missing

Bias in NLP is often a question of who is under-served (Blodgett et al., 2020). Here the risks are concrete: MPs with unusual or inconsistently written names link less often, so their speeches are harder to find; the corpus has gaps (it stops in July 2024, and the PDF extraction lost numbers); and the app works only in English, while most Ghanaians speak a Ghanaian language at home (Azunre et al., 2021b). Our fairness audit (`eval/results/f-fairness/`) measures coverage and search quality by region, party and gender, and the Twi extension (`eval/results/t-twi/`) tests whether questions in Twi reach the same speeches.

## 4.4 Data, licences and consent

- **Public record, public figures.** Hansard is a public record of what MPs said in their public role. The app does not log visitors' questions, and the web server keeps no access log.
- **Licences.** The 2005–2024 corpus is CC BY-NC-ND 4.0, so the project is non-commercial and the corpus is never redistributed: it is downloaded onto the server by a script and kept out of the public repository.
- **Respecting the source.** Parliament's website disallows automated access to the folder holding the PDFs (its `robots.txt`). We listed them automatically, which is allowed, and downloaded the 214 files by hand.
- **The user study.** Participants gave verbal consent, could stop at any time, and we recorded no names, contact details, audio or screen recordings; only anonymous totals are reported.

## 4.5 Misuse and over-trust

The app could be used selectively, quoting the one speech that fits a narrative. Citations make selective quoting easy to check but do not prevent it. A larger risk is over-trust: a fluent summary can feel more authoritative than it is (Weidinger et al., 2021). The user study asked participants whether they trust the summary and whether the sources helped them check it, and the interface puts the speeches, not the summary, at the centre. Finally, the app spends money on every answer; a daily cap (US$2) keeps it from being run up by one visitor, at the cost of answers stopping for everyone until the next day.
