"""A second machine opinion on the four hand-check sheets, from TypeSafe's Jev (#7, #13, #62).

    TYPESAFE_API_KEY=... uv run --with typesafe-sdk python eval/results/j-jev-check/jev_check.py [links claims pairs promises]

Each sheet already holds Claude's label (pre-filled for a person to review). Jev answers the same judgement as typed
questions; code turns its probabilities into a label and marks `review=yes` wherever Jev and Claude disagree or Jev is
unsure, so the person only has to read those rows. Adds `jev` and `review` columns to each sheet, and saves IDs and
labels only (no speech text) to this folder.

Jev makes the judgements; the rules that turn them into a label are the functions below (decisions in code).

Reads (and rewrites, adding the two columns): ../d-link-check/sheet.csv (100 speaker links),
data/checks/g_claims.csv (63 cited claims), data/checks/q_pairs.csv (50 question pairs) and
data/checks/promise_sheet.csv (200 promise rows); common/mps.csv for the link questions. The sheets in
data/checks/ hold speech text and stay out of git.
Writes: links.jsonl, claims.jsonl, pairs.jsonl and promises.jsonl (Jev's raw answers, ids and probabilities)
and summary.json (rows, agree and to_review per sheet). After this, Joseph decided the rows marked
review=yes (person_decisions.csv), and each folder's scorer (d-link-check, g-cited-answers/person_check.py,
r-question-set/person_check.py, p-promises/score.py) scores the final labels. run.md has the counts.
"""

import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from typesafe_sdk import Choice, Noul, TypeSafeClient

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.answer.verify import Q_SUPPORT  # noqa: E402

MODEL = "jev-latest"
YES, NO = 0.7, 0.3  # Noul thresholds: between them the question is not settled, so a person looks

# --- Every question Jev is asked, in one place -------------------------------------------------------------------
Q_LINK = {"same_person": Noul(instructions="`printed_speaker` refers to `linked_mp`")}
Q_LINK_OTHERS = {**Q_LINK, "could_be_other": Noul(
    instructions="`printed_speaker` could refer to one of `other_mps_with_this_surname` instead of `linked_mp`")}
Q_CLAIM = Q_SUPPORT  # the app's own claim check (pipeline/answer/verify.py)
Q_RELEVANT = {
    "answers_question": Noul(
        instructions="`speech` tells a voter something about the topic of `question`",
        criteria={"true": "The speech discusses the topic the voter asked about, such as the project, policy or issue named.",
                  "false": "The speech only mentions a related sector in passing, or is about another topic."},
    ),
}
Q_PLEDGE = {
    "concrete_pledge": Noul(
        instructions="`sentence` promises that a specific, checkable thing will be done",
        criteria={"true": "A journalist could later check whether it happened: a named road, school, hospital, payment, appointment or programme with a clear deliverable.",
                  "false": "A plan in general ministry language, a hedged intention, a promise to the House itself (to brief it, supply details), procedure, a question or an opinion."},
    ),
}
Q_FOLLOWUP = {
    "status": Choice(
        instructions="What does `later_speech` report about the pledge in `pledge`?",
        criteria={
            "done": "It reports that this same project in the same place was finished.",
            "in_progress": "It reports that this same project is under way.",
            "not_done": "It reports that this same project was not started, stalled or was abandoned.",
            "repeated": "It makes the same pledge again.",
            "unrelated": "It is about another project, place or topic, or general progress in the sector.",
        },
    ),
}
# ---------------------------------------------------------------------------------------------------------------------


def noul_label(p: float) -> str:
    """Turn Jev's probability into "yes" (0.7 or more), "no" (0.3 or less) or "unsure" (between)."""
    return "yes" if p >= YES else "no" if p <= NO else "unsure"


def link_label(a) -> str:
    """Label a link answer: "no" if Jev doubts it is the same person, "yes" only if no other MP could be meant.

    Another sitting MP with the printed surname is asked about only when code finds one; when none is
    found, could_be_other counts as 0.

    Args:
        a: Jev's answer to Q_LINK or Q_LINK_OTHERS.

    Returns:
        "yes", "no" or "unsure".
    """
    same = a.nouls["same_person"].noul
    other = a.nouls["could_be_other"].noul if "could_be_other" in a.nouls else 0.0
    if same <= NO:
        return "no"
    if same >= YES and other <= NO:
        return "yes"
    return "unsure"


CLAIM_MAP = {"supports": "yes", "partly_supports": "partly", "says_nothing": "no", "contradicts": "no"}


def _rows(path):
    """Read a sheet into a list of dicts; the field size limit is raised because some cells hold a whole speech."""
    csv.field_size_limit(sys.maxsize)
    return list(csv.DictReader(open(path, encoding="utf-8")))


def _write(path, rows):
    """Write the rows back to the sheet, keeping the column order of the first row."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def run(client, name, path, id_col, claude_col, ask):
    """Ask Jev about every row of one sheet, fill `jev` and `review`, and save Jev's raw answers.

    ask(row) -> (state, questions, to_label). Rows where ask returns state None are skipped. Eight
    threads call Jev at once. review is "yes" wherever Jev's label differs from Claude's; an "unsure" from
    Jev differs from any firm label of Claude's, so it is flagged too.

    Args:
        client: an open TypeSafeClient.
        name: the sheet's short name, used for <name>.jsonl.
        path: the sheet's CSV file.
        id_col: the column with the row id.
        claude_col: the column with Claude's label.
        ask: builds Jev's state, questions and label rule for a row.

    Returns:
        {"rows": n, "agree": n, "to_review": n}.
    """
    rows = _rows(path)

    def one(r):
        """Ask Jev about one row; (None, None) when ask() skips it, else (label, Jev's raw answer as a dict)."""
        state, qs, to_label = ask(r)
        if state is None:
            return None, None
        a = client.system_one(state=state, questions=qs)
        return to_label(a), json.loads(a.model_dump_json())

    with ThreadPoolExecutor(8) as pool:
        got = list(pool.map(one, rows))
    out = []
    for r, (label, raw) in zip(rows, got):
        if label is None:
            continue
        r["jev"] = label
        r["review"] = "yes" if label != r[claude_col] else ""
        out.append({"id": r[id_col], "claude": r[claude_col], "jev": label, "answers": raw})
    _write(path, rows)
    (HERE / f"{name}.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))
    agree = sum(o["claude"] == o["jev"] for o in out)
    return {"rows": len(out), "agree": agree, "to_review": len(out) - agree}


def main():
    """Run Jev on the sheets named on the command line (all four if none) and update summary.json.

    The summary of sheets not rerun is kept from the old summary.json, so one sheet can be redone alone.
    """
    sys.path.insert(0, str(ROOT))
    from common.contracts import read_mps
    from pipeline.data.link_speakers import key, speaker_tokens

    mps = read_mps(ROOT / "common" / "mps.csv")

    def others(r):
        """Other MPs sitting that day whose name contains the printed surname (an exact lookup, so it is code's job)."""
        tokens = speaker_tokens(r["speaker_raw"])
        if not tokens:
            return []
        sur, d = key(tokens[-1]), r["sitting_date"]
        return sorted({f"{m.name} ({m.party}, {m.constituency})" for m in mps
                       if m.start_date <= d <= (m.end_date or "9999") and m.name != r["linked_mp"]
                       and (sur in {key(w) for w in m.name.replace("-", " ").split()} or sur in key(m.name))})

    def link(r):
        """Build Jev's state and questions for one link row, adding the other MPs only when there are some."""
        state = {"printed_speaker": r["speaker_raw"], "date": r["sitting_date"],
                 "linked_mp": f"{r['linked_mp']} ({r['party']}, {r['constituency']})"}
        alt = others(r)
        if alt:
            state["other_mps_with_this_surname"] = alt
        return state, Q_LINK_OTHERS if alt else Q_LINK, link_label

    claim = lambda r: ({"question": r["question"], "claim": r["claim"], "speech": r["cited_speech"]}, Q_CLAIM,
                       lambda a: CLAIM_MAP[a.choices["support"].choice])
    relevant = lambda r: ({"question": r["question"], "speech": r["speech"]}, Q_RELEVANT,
                          lambda a: noul_label(a.nouls["answers_question"].noul))

    def promise(r):
        """Build Jev's state and questions for one promise row: pledge detection or follow-up status."""
        if r["part"] == "detect":
            return ({"sentence": r["promise_or_sentence"], "sentences_around_it": r["around_it_or_later_speech"]}, Q_PLEDGE,
                    lambda a: noul_label(a.nouls["concrete_pledge"].noul))
        return ({"pledge": r["promise_or_sentence"], "later_speech": r["around_it_or_later_speech"]}, Q_FOLLOWUP,
                lambda a: a.choices["status"].choice)

    with TypeSafeClient(model=MODEL, api_key=os.environ["TYPESAFE_API_KEY"], timeout=120.0) as client:
        jobs = {
            "links": ("links (#7)", HERE.parent / "d-link-check" / "sheet.csv", "check_id", "correct", link),
            "claims": ("claims (#13)", ROOT / "data" / "checks" / "g_claims.csv", "claim_id", "person", claim),
            "pairs": ("question pairs (#62)", ROOT / "data" / "checks" / "q_pairs.csv", "check_id", "person", relevant),
            "promises": ("promises (#62)", ROOT / "data" / "checks" / "promise_sheet.csv", "id", "gold", promise),
        }
        only = sys.argv[1:] or list(jobs)  # e.g. `jev_check.py links` reruns one sheet
        old = json.loads((HERE / "summary.json").read_text()) if (HERE / "summary.json").exists() else {}
        summary = {**old, "model": MODEL, "thresholds": [NO, YES]}
        for k in only:
            label, path, id_col, col, ask = jobs[k]
            summary[label] = run(client, k, path, id_col, col, ask)
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
