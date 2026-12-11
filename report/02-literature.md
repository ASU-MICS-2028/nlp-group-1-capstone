# 2. Literature Review

*Draft by Joseph (with Claude), 10 Dec. Sources are in `references.md`; every one was checked against its publisher, the ACL Anthology, arXiv or the organisation's own site on 10 Dec 2026.*

## 2.1 Parliamentary records as NLP data

Parliamentary debates are a well-studied resource. The ParlaMint project built comparable, annotated corpora for 17 European parliaments, with speakers linked to metadata such as party and role (Erjavec et al., 2023). A systematic review of 61 studies on sentiment and position-taking in parliamentary debates found that most work targets a few Western parliaments, uses supervised classifiers trained on votes or hand labels, and rarely evaluates on speaker-level questions a citizen would ask (Abercrombie & Batista-Navarro, 2020). The Ghanaian text we use comes from the PoliticalDebatesCorpus, assembled to pre-train the RooseBERT political language model (Dore et al., 2025); it was built for language modelling, not for citizens, and has no link from speakers to MPs. African parliaments are almost absent from this literature, and none of the work we found serves the citizen question "what did *my* representative say?".

## 2.2 Finding the right speeches

Lexical retrieval with BM25 (Robertson & Zaragoza, 2009) remains a strong first stage. Cross-encoders that read the query and a passage together and re-score the top results improved ranking sharply on MS MARCO (Nogueira & Cho, 2019). Dense bi-encoders map queries and passages into one vector space (Reimers & Gurevych, 2019); the BGE family is among the strongest open models of this kind (Xiao et al., 2024). We compare all three on our own test set (Section 3) rather than assuming the benchmark ranking transfers to noisy Hansard text.

## 2.3 Answering from the record

Retrieval-augmented generation (RAG) conditions a language model on retrieved documents, so its answers can draw on a corpus it was not trained on (Lewis et al., 2020). The alternative is to rely on what a model has memorised. Models answer poorly about rare, "long-tail" facts (Kandpal et al., 2023; Mallen et al., 2023), and an MP's remarks about one road in one constituency are exactly that. MeMo (Quek et al., 2026) revives the memorisation route: it fine-tunes a small "memory" model on question-answer pairs generated from a corpus and beats retrieval on multi-hop benchmarks, but gives no citations. We test that trade-off directly on Hansard.

Fluent answers can still be unsupported: hallucination is a central failure of text generation (Ji et al., 2023). Two lines of work address it. The first asks models to cite their sources and measures whether citations support the claims, as in the ALCE benchmark (Gao et al., 2023). The second defines what "attributable to identified sources" means and how people should judge it (Rashkin et al., 2023), and automates parts of that judgement (Es et al., 2024). Our writer must cite one of the retrieved speeches for every claim, and we measure support with a model judge checked by a person.

## 2.4 Stance and topics without labelled data

Stance detection asks whether a text is for or against a target (Mohammad et al., 2016). Without labelled data, a classifier can be built from natural language inference: each label becomes a hypothesis the model accepts or rejects (Yin et al., 2019), typically with DeBERTa models (He et al., 2021; He et al., 2023). Large language models now do zero-shot stance by prompting (Weinzierl & Harabagiu, 2024), but they can lean on stereotypes about a speaker's group (Dubreuil et al., 2025), which matters when the targets are political parties. We compare an NLI model with an LLM, and fix the target as "the government's policy or record", which is only well defined once the model knows the date. Topic assignment uses embedding similarity to a fixed list of topics (Xiao et al., 2024), so charts stay comparable across MPs.

## 2.5 Speech and Ghanaian languages

Whisper, trained on 680,000 hours of weakly supervised audio, is a strong general speech recogniser (Radford et al., 2023), but its error rate rises on African accents. AfriSpeech-200 provides 200 hours of African-accented English to adapt it (Olatunji et al., 2023); our Prosit 3 work fine-tuned Whisper-small on it. For text, participatory projects such as Masakhane showed how to build machine translation for African languages with their speakers (Nekoto et al., 2020), and GhanaNLP released an English–Twi parallel corpus and the Khaya translator (Azunre et al., 2021a, 2021b).

## 2.6 The gap

Parliamentary monitoring organisations publish records (Mandelbaum, 2011; Odekro, n.d.), and TheyWorkForYou shows what a searchable Hansard can do (mySociety, n.d.). Research on parliamentary text, retrieval and cited generation is mature but evaluated on Western data and benchmarks. No published system lets a Ghanaian citizen ask, in plain words, what their own MP said, and check every sentence of the answer against the record. That is the gap this project fills, with an evaluation on Ghanaian data for each stage.
