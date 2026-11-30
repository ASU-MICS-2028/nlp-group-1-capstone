# Evaluation

Every stage is scored on its **own fixed test set**, always the same way, so comparisons between variants mean something. Every result goes in [`results/`](results/README.md), and **a number in the report must come from there**.

| Test set | What it measures | Owner | Used by |
|---|---|---|---|
| `questions.csv` | Retrieval (Recall@k, nDCG@10, MRR), answer faithfulness and citation accuracy, MeMo vs RAG, the app end to end | Michael (R) | R, G, M, A |
| D's linking set (issue #7) | Speaker → MP linking accuracy | Bernard (D) | D |
| C's stance set (issue #15) | Stance macro-F1 | Eric (C) | C |
| A's town list (issue #18) | Town → constituency accuracy | Joseph (A) | A |

`questions.csv` columns: `qid, question, mp_id, topic, relevant_utt_ids`. `topic` comes from [`../common/topics.csv`](../common/topics.csv); `relevant_utt_ids` is `;`-separated (decision 0003).

Rules:
- **Never change a test set or its scorer in the same PR as the thing it measures.** Changing one needs a decision record.
- Label against the fixed topic list only.
- No test example may appear in anything a model is trained or tuned on.
