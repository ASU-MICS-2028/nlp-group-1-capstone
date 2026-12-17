# 4. Ethical Analysis

NLP systems act on people who never chose to use them (Hovy & Spruit, 2016): here, the MPs whose words we summarise and the voters who act on our summaries.

## 4.1 Putting words in an MP's mouth

The worst error is telling a voter their MP said something they did not. Three stages can cause it.

- **Wrong speaker.** A speech linked to the wrong MP misattributes a real person's words. The linker therefore links only when exactly one sitting MP fits the name and otherwise says "unknown" (decision 0003), which keeps about a sixth of named-member speeches out of reach: a recall cost we accept. A person's check of 100 random links found no wrong one.
- **Invented claims.** Language models produce fluent, unsupported text (Ji et al., 2023; Bender et al., 2021). Every claim must cite a speech the writer was given; a second model from another company then removes claims their speech does not back, and the visitor can open every cited speech. The page says plainly that the summary is written by AI and that the speeches are the record.
- **Memorised answers.** In our MeMo comparison, answers from memory were almost never supported by a speech, so the app uses retrieval with citations only.

## 4.2 Labelling political positions

Labelling a speech as backing or criticising the government is a political judgement made by a machine, and zero-shot LLM stance can lean on stereotypes about a speaker's group (Dubreuil et al., 2025). We met the opposite failure on our own site: a 2025 NDC Finance Minister blaming the previous government's debts was labelled as criticising the government, because the model knew neither who governed nor who was speaking. Giving it both fixed that case, but telling the model a speaker is in opposition also made it call more neutral speeches "criticising" (Section 3.3): the context that corrects one error can introduce a bias of its own. The page therefore describes the label as "as read by AI", gives its agreement with a stronger model (about 8 in 10), and puts the speech next to it.

A "broken promise" label could likewise become a campaign weapon, and most pledges depend on ministries, not the MP, so promise tracking shows evidence only, never a verdict (decision 0010).

## 4.3 Whose voices are missing

Bias in NLP is often a question of who is under-served (Blodgett et al., 2020). Here the risks are concrete: MPs whose names are unusual or printed inconsistently link less often, so their speeches are harder to find; speeches before August 2024 have lost their figures; and the app works in English, while most Ghanaians speak a Ghanaian language at home (Azunre et al., 2021b).

Our audit (Section 3.3) put numbers on this. Women MPs and governing-party backbenchers have thinner records, mostly because they speak less in the House, so the app more often answers that they have said nothing on a topic; for a few MPs, such as one woman MP with 96 speeches linked and about 106 more possibly missed, half the record is out of reach and the page does not say so. People in Accra who type their neighbourhood are not told their MP. Twi speakers can ask in Twi, and the best translator finds the same top speeches as the English question 6 times in 10; the speeches themselves stay in English, which is the language of the record. Voice input mishears Ghanaian names, so it never chooses the MP.

## 4.4 Data, licences and consent

- **Public record and licences.** Hansard records MPs' public role, and the app does not log visitors' questions. The 2005–2024 corpus is CC BY-NC-ND 4.0, so the project is non-commercial and the corpus stays out of the public repository. Parliament's `robots.txt` disallows automated access to its PDFs, so we downloaded the 214 files by hand.
- **The user study.** Participants give verbal consent, can stop at any time, and we record no names, contact details, audio or screen; only anonymous totals are reported.

## 4.5 Misuse and over-trust

Citations make selective quoting easy to check but do not prevent it. A larger risk is over-trust: a fluent summary can feel more authoritative than it is (Weidinger et al., 2021), which the user study measures. And every answer costs money: a US$2 daily cap stops one visitor running up the bill, at the cost of answers pausing for everyone until the next day.
