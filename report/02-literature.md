# 2. Literature Review

## 2.1 Parliamentary records as NLP data

The ParlaMint project built comparable, annotated corpora for 17 European parliaments, with speakers linked to party and role [@erjavec2023]. A review of 61 studies of position-taking in parliamentary debates found that most target a few Western parliaments and train on votes or hand labels [@abercrombie2020]. Our 2005–2024 Ghanaian text comes from the PoliticalDebatesCorpus, built to pre-train the RooseBERT language model [@dore2025], which does not link speakers to MPs. African parliaments are almost absent from this literature.

Knowing who spoke is a record-linkage problem: deciding when two records name the same person [@fellegi1969; @christen2012]. Mature corpora solve it with official member IDs: ParlSpeech V2 holds 6.3 million speeches from nine parliaments, each tied to its speaker and party [@rauh2020]. Neural entity linking matches a mention to a knowledge-base entry from its context [@wu2020], but needs labelled links that Ghana does not have. The Hansard prints one MP several ways ("Mr Iddrisu", "Alhaji Haruna Iddrisu"), so we link a name only when exactly one sitting MP fits, giving up coverage for precision.

## 2.2 Finding the right speeches

BM25 [@robertson2009] remains a strong first stage. Cross-encoders that read the query and a passage together and re-score the top results improved ranking sharply on MS MARCO [@nogueira2019]. Dense bi-encoders map queries and passages into one vector space [@reimers2019]; the BGE family is among the strongest open models of this kind [@xiao2024]. We compare all three on our own test set rather than assume the benchmark ranking transfers to noisy Hansard text.

## 2.3 Answering from the record

Retrieval-augmented generation (RAG) conditions a language model on retrieved documents [@lewis2020]. The alternative is to rely on what a model has memorised, but models answer poorly about rare, "long-tail" facts [@kandpal2023; @mallen2023], and an MP's remark about one road in one constituency is exactly that. MeMo [@quek2026] revives memorisation: it fine-tunes a small "memory" model on question–answer pairs generated from a corpus and beats retrieval on multi-hop benchmarks, but gives no citations. We test that trade-off on Hansard.

Fluent answers can still be unsupported [@ji2023]. Work on attribution asks models to cite sources and measures whether citations support the claims [@gao2023; @rashkin2023], and automates that judgement [@es2024]. Our writer must cite a retrieved speech for every claim, and a second model from another company checks each claim against its speech before the page shows it.

## 2.4 Stance and topics without labelled data

Stance detection asks whether a text is for or against a target [@mohammad2016]. Without labelled data, a classifier can be built from natural language inference, turning each label into a hypothesis [@yin2019], typically with DeBERTa [@he2021; @he2023]. Large language models now do zero-shot stance by prompting [@weinzierl2024], but can lean on stereotypes about a speaker's group [@dubreuil2025]. We compare an NLI model with an LLM, with the target fixed as "the government's policy or record", which is only well defined once the model knows the date and the speaker. Topics come from embedding similarity to a fixed list [@xiao2024], so charts stay comparable across MPs.

## 2.5 Speech and Ghanaian languages

Whisper, trained on 680,000 hours of weakly supervised audio, is a strong general speech recogniser [@radford2023], but its error rate rises on African accents; AfriSpeech-200 provides 200 hours of African-accented English to adapt it [@olatunji2023], which our Prosit 3 work did for Whisper-small. For text, Masakhane showed how to build machine translation for African languages with their speakers [@nekoto2020], and GhanaNLP released an English–Twi parallel corpus and the Khaya translator [@azunre2021a; @azunre2021b]. At a larger scale, Meta's MMS trained one speech recogniser for 1,107 languages, mostly from readings of religious texts [@pratap2024], and NLLB-200 translates between 200 languages, Twi among them [@nllb2024]. For Ghana itself, UGSpeechData offers about 5,000 hours of speech in Akan, Ewe, Dagbani, Dagaare and Ikposo [@wiafe2025], enough to train a Twi recogniser, which we leave to future work.

## 2.6 The gap

Ghana's Odekro publishes Hansards and MP profiles [@odekro], and the UK's TheyWorkForYou shows what a searchable Hansard can do [@mysociety]. Work on parliamentary questions studies them as rhetoric [@zhang2017], not as a way for citizens to question the record. But no published system lets a Ghanaian ask, in plain words, what their own MP said, and check every sentence of the answer against the record. This project fills that gap, evaluating each stage on Ghanaian data.
