from pipeline.memo.compare import judge_requests, questions, score

Q = {"qid": "q001", "mp_id": "a", "prompt": "Ama, MP for X: roads?", "relevant": ["corpus:2020-01-01:00001"]}
NONE = {"qid": "q093", "mp_id": "a", "prompt": "Ama, MP for X: Bawku?", "relevant": []}
TEXTS = {"corpus:2020-01-01:00001": "Roads are bad.", "corpus:2021-01-01:00002": "Tolls."}


def test_questions_name_the_mp_and_keep_only_the_five_subset_mps():
    qs = questions()
    assert len(qs) == 22
    q1 = next(q for q in qs if q["qid"] == "q001")
    assert q1["prompt"].startswith("Osei Kyei Mensah Bonsu, MP for Suame: ") and "road tolls" in q1["prompt"]
    assert next(q for q in qs if q["qid"] == "q093")["relevant"] == []


def test_judge_asks_about_citation_and_relevant_speeches_per_claim():
    pred = {"system": "rag-1xN", "qid": "q001", "summary": "s", "claims": [
        {"text": "Said roads are bad", "utt_ids": ["corpus:2020-01-01:00001"]},
        {"text": "Invented", "utt_ids": []}]}
    ids = [r["custom_id"] for r in judge_requests(pred, Q, TEXTS)]
    assert ids == ["rag-1xN__q001__acc", "rag-1xN__q001__0__cited", "rag-1xN__q001__0__rel", "rag-1xN__q001__1__rel"]


def test_no_answer_question_is_not_judged_for_accuracy():
    pred = {"system": "memo-1xN", "qid": "q093", "summary": "s", "claims": [{"text": "x", "utt_ids": []}]}
    assert judge_requests(pred, NONE, TEXTS) == []  # no citation, no relevant speech: nothing can support it


def test_score_counts_accuracy_faithfulness_and_traceability():
    preds = [
        {"system": "s", "qid": "q001", "claims": [{"text": "a", "utt_ids": ["u"]}, {"text": "b", "utt_ids": []}]},
        {"system": "s", "qid": "q093", "claims": []},                       # refused: correct
        {"system": "s", "qid": "q094", "claims": [{"text": "c", "utt_ids": []}]},  # answered a no-answer question
    ]
    qs = {"q001": Q, "q093": NONE, "q094": {**NONE, "qid": "q094"}}
    v = {"s__q001__acc": "partly", "s__q001__0__cited": "yes", "s__q001__1__rel": "yes"}
    s = score(preds, qs, v)["s"]
    assert s["accuracy"] == {"correct": 1, "partly": 1, "wrong": 1, "n": 3}
    assert s["faithful"] == "2/3" and s["traceable"] == "1/3"


def test_judge_sees_the_relevant_speeches_the_answer_used_first():
    many = {**Q, "relevant": [f"corpus:2020-01-{d:02d}:00001" for d in range(1, 12)]}
    texts = {u: f"speech {u}" for u in many["relevant"]}
    used = many["relevant"][-1]  # the newest: past the cap if relevant speeches were taken in order
    pred = {"system": "s", "qid": "q001", "summary": "", "claims": [{"text": "x", "utt_ids": [used]}]}
    acc = judge_requests(pred, many, texts)[0]
    assert used in acc["params"]["messages"][0]["content"]
