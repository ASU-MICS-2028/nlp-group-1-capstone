"""Slot M: memo_answer(question) -> Answer (decision 0003), MeMo-style (issue #11).

An executive (Claude Opus at low effort, the same model as G) cannot see any speech. It asks the memory model
(Qwen2.5-1.5B-Instruct + the LoRA adapter from train_kaggle.py) at most 4 sub-questions, then at most 4 follow-ups,
then writes the answer in G's claim format. The memory model was trained on answers that start "On <date>, <MP> said",
so every claim carries a speaker and a date: its utt_ids are the subset speeches by that MP on that date. A speaker that
matches no subset MP (or more than one), or a date with no speech, gives empty utt_ids: that is the traceability finding.

The question must name the MP (the eval prepends "<name>, MP for <seat>:" to the voter's question). The real memory
model needs a GPU: on Kaggle, set MEMO_ADAPTER=<adapter dir> and LLM_API_KEY (a Kaggle Secret). Tests pass a fake
memory and a fake client. Speeches are looked up in the whole 1xN subset, at 0xN too.

Run: no command of its own. compare.py calls memo_answer once per question (`compare memo 1xN` or `memo 0xN`), with
the memory model running on Modal (modal_memory.py).
Reads: eval/results/m-memo/subset.csv (which speeches each MP gave on each day) and common/mps.csv (MP names).
Writes: nothing; the trace list it is given gets the token counts of each Claude call and every question and reply.
Place in the pipeline: subset.py picks the speeches, make_qa.py writes the training pairs, train_kaggle.py trains the
memory model, this file answers with it, and compare.py scores the answers against RAG (eval/results/m-rag-vs-memo).
"""

import csv
import json
import os
import re
from functools import cache
from pathlib import Path

from common.contracts import Answer, Claim

ROOT = Path(__file__).resolve().parents[2]
SUBSET = ROOT / "eval" / "results" / "m-memo" / "subset.csv"
MAX_ASK = 4
SYSTEM = (
    "You answer questions about what Ghanaian Members of Parliament said in Parliament. You cannot see the speeches. "
    "You can only ask a small memory model trained on them. It answers like 'On 2019-03-12, <MP> said ...' and it can "
    "be wrong or make things up, so ask clear questions that name the MP, and trust only consistent answers.")
STEP1 = ("Question: {question}\n\nWrite at most 4 short questions to ask the memory model, each naming the MP and the "
         "subject and making sense on its own.")
STEP2 = ("Question: {question}\n\nWhat the memory model said so far:\n{notes}\n\nWrite at most 4 follow-up questions "
         "that would fill real gaps (dates, what exactly the MP asked for, how their view changed). An empty list if "
         "none are needed.")
STEP3 = ("Question: {question}\n\nWhat the memory model said:\n{notes}\n\nWrite a short answer for a voter. Each claim "
         "is one short sentence, with the MP's full name and the date (YYYY-MM-DD) the memory model gave for it. Use "
         "only what the memory model said. If it said nothing about the subject, return no claims and say so in the "
         "summary. Plain English.")
QUESTIONS = {"type": "object", "additionalProperties": False, "required": ["questions"],
             "properties": {"questions": {"type": "array", "items": {"type": "string"}}}}
FINAL = {"type": "object", "additionalProperties": False, "required": ["summary", "claims"], "properties": {
    "summary": {"type": "string"},
    "claims": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                          "required": ["text", "speaker", "date"],
                                          "properties": {"text": {"type": "string"}, "speaker": {"type": "string"},
                                                         "date": {"type": "string"}}}}}}
REFUSAL = "The memory model knows nothing about that."


def ask(model, tok, question: str, max_new_tokens: int = 200) -> str:
    """One greedy answer from the memory model (also used by train_kaggle.py's probe).

    The question goes through the model's chat template, as in training, so the model sees the same format it
    learned. Greedy decoding (no sampling) gives the same reply to the same question every time.

    Args:
        model: the Qwen2.5-1.5B-Instruct model with the LoRA adapter.
        tok: its tokenizer.
        question: one question, naming the MP.
        max_new_tokens: the longest reply, in tokens.

    Returns:
        The reply text only (the prompt tokens are cut off), stripped of spaces.
    """
    import torch
    prompt = tok.apply_chat_template([{"role": "user", "content": question}], add_generation_prompt=True, tokenize=False)
    ids = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tok.pad_token_id)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()


@cache
def load_memory(adapter: str | None = None):
    """Load the memory model once (cached) and return a function that asks it one question.

    Needs a CUDA GPU: it runs on Kaggle or inside modal_memory.py, never on a laptop (decision 0006).

    Args:
        adapter: the folder train_kaggle.py saved the adapter to; defaults to the MEMO_ADAPTER environment variable.

    Returns:
        memory(question) -> reply text.
    """
    import torch
    from peft import AutoPeftModelForCausalLM
    from transformers import AutoTokenizer
    adapter = adapter or os.environ["MEMO_ADAPTER"]
    model = AutoPeftModelForCausalLM.from_pretrained(adapter, torch_dtype=torch.float16, device_map="cuda").eval()
    tok = AutoTokenizer.from_pretrained(adapter)

    def memory(q):
        """Ask the loaded memory model one question."""
        return ask(model, tok, q)
    return memory


def _norm(name: str) -> str:
    """Lowercase a name and keep only its letters, one space between words, so spellings can be matched."""
    return " ".join(re.sub(r"[^a-z]+", " ", name.lower()).split())


@cache
def _index(subset: Path = SUBSET, mps_csv: Path = ROOT / "common" / "mps.csv"):
    """(name -> mp_ids, (mp_id, date) -> utt_ids) for the MPs and speeches in the subset.

    Every name and name variant in mps.csv is indexed, but only for MPs who have a speech in the subset, so a
    claim can only link to a speech the memory model was trained on. The date is the middle part of the utt_id
    ("corpus:2019-03-12:00042"). Cached: the two files are read once.

    Args:
        subset: subset.csv, written by subset.py.
        mps_csv: common/mps.csv.

    Returns:
        (names, by_day): normalised name -> set of mp_ids, and (mp_id, date) -> list of utt_ids.
    """
    by_day, ids = {}, set()
    for r in csv.DictReader(open(subset, encoding="utf-8")):
        by_day.setdefault((r["mp_id"], r["utt_id"].split(":")[1]), []).append(r["utt_id"])
        ids.add(r["mp_id"])
    names = {}
    for r in csv.DictReader(open(mps_csv, encoding="utf-8")):
        if r["mp_id"] in ids:
            for n in [r["name"]] + r["name_variants"].split(";"):
                names.setdefault(_norm(n), set()).add(r["mp_id"])
    return names, by_day


def utt_ids(speaker: str, date: str) -> tuple[str, ...]:
    """The subset speeches a MeMo claim points to: those by that MP on that date.

    A name that matches no subset MP, or more than one, links to nothing: a wrong MP is worse than none
    (decision 0003). An empty result is how MeMo's untraceable claims show up in the scores.

    Args:
        speaker: the MP's name as the executive wrote it in the claim.
        date: the date the memory model gave, YYYY-MM-DD.

    Returns:
        The matching utt_ids, sorted; () if the name or the date matches nothing.
    """
    names, by_day = _index()
    mp = names.get(_norm(speaker), set())
    if len(mp) != 1:  # no MP or an ambiguous name: no link
        return ()
    mp_id = list(mp)[0]  # the one MP the name matches
    return tuple(sorted(by_day.get((mp_id, date), [])))


def memo_answer(question: str, memory=None, client=None, trace: list | None = None) -> Answer:
    """Answer a voter's question from the memory model alone, in the same Answer format as the cited answers.

    Steps:
      1. The executive (Claude, MODEL in common/llm.py, effort low) writes up to MAX_ASK questions for the memory
         model, and each is asked.
      2. Seeing those replies, it writes up to MAX_ASK follow-ups, and each is asked. So at most 8 questions.
      3. It writes the answer from the replies only, each claim with the MP's name and a date.
      4. Each claim gets its utt_ids from utt_ids(speaker, date), the only way to trace MeMo back to a speech.
    Every call uses a JSON schema, so the reply always parses.

    Args:
        question: the voter's question, prefixed with "<name>, MP for <seat>:".
        memory: memory(question) -> reply; defaults to load_memory() (needs a GPU).
        client: an Anthropic client; defaults to common.llm.client(). Tests pass a fake one.
        trace: if a list is given, each call's token counts and all the questions and replies are added to it.

    Returns:
        An Answer; its summary is REFUSAL when the executive wrote an empty one.
    """
    if client is None:
        from common.llm import client as make_client
        client = make_client()
    memory = memory or load_memory()
    from common.llm import MODEL

    def call(prompt, schema):
        """One executive call with SYSTEM and a JSON schema; returns the parsed JSON."""
        r = client.messages.create(model=MODEL, max_tokens=3000, system=SYSTEM,
                                   messages=[{"role": "user", "content": prompt}],
                                   output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}})
        if trace is not None:
            trace.append({"usage": [r.usage.input_tokens, r.usage.output_tokens]})
        return json.loads("".join(b.text for b in r.content if b.type == "text"))

    notes = []
    for step in (STEP1, STEP2):
        text = "\n".join(f"Q: {q}\nA: {a}" for q, a in notes)
        for q in call(step.format(question=question, notes=text), QUESTIONS)["questions"][:MAX_ASK]:
            notes.append((q, memory(q)))
    if trace is not None:
        trace.append({"notes": notes})
    out = call(STEP3.format(question=question, notes="\n".join(f"Q: {q}\nA: {a}" for q, a in notes)), FINAL)
    claims = tuple(Claim(c["text"], utt_ids(c["speaker"], c["date"])) for c in out["claims"])
    return Answer(out["summary"] or REFUSAL, claims)
