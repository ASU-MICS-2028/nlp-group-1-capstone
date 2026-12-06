from pipeline.promises.candidates import candidates, sentences


def test_sentences_split_on_end_marks():
    assert sentences("I will build it. Thank you! Is that so?") == ["I will build it.", "Thank you!", "Is that so?"]


def test_keeps_commitment_sentences_only():
    text = ("Mr Speaker, I thank you. I will ensure that the Tamale to Bolgatanga road is completed. "
            "The Government shall construct a new hospital at Walewale. We discussed the weather.")
    assert candidates(text) == [
        "I will ensure that the Tamale to Bolgatanga road is completed.",
        "The Government shall construct a new hospital at Walewale.",
    ]


def test_drops_procedural_will():
    # the Speaker's business, not a pledge
    assert candidates("I will now call on the Hon Minister. I will put the Question. The House will adjourn.") == []


def test_glued_words_from_the_pdf_still_match():
    # the corpus lost spaces at line breaks
    assert candidates("Mr Speaker, I willensure that theroad toYendi is tarred. We will see.") == [
        "Mr Speaker, I willensure that theroad toYendi is tarred."]
