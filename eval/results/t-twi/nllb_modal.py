"""Add Meta's NLLB-200 to the 30-question Twi search test (#140), on a Modal GPU.

    uv run modal run eval/results/t-twi/nllb_modal.py      # -> nllb-600m_raw.tsv, nllb-3.3b_raw.tsv
    uv run python eval/results/t-twi/khaya_web.py nllb-600m   # search with those translations, score
    uv run python eval/results/t-twi/khaya_web.py nllb-3.3b

Translates each Twi question (twi_Latn) to English (eng_Latn) with beam search 4, nothing else changed. The raw
files have the same shape as khaya_raw.tsv (qid, 200, reply as a JSON string), so the same scorer reads them.

Reads: questions.csv (the twi column). Writes: nllb-600m_raw.tsv and nllb-3.3b_raw.tsv here, and prints every
translation (saved as nllb_modal.log). Runs on a Modal L4; the run cost under US$0.10 (run.md).
"""

import csv
import json
from pathlib import Path

import modal

MODELS = {"nllb-600m": "facebook/nllb-200-distilled-600M", "nllb-3.3b": "facebook/nllb-200-3.3B"}
app = modal.App("mp-nllb-twi")
image = modal.Image.debian_slim(python_version="3.12").pip_install("torch", "transformers", "sentencepiece", "accelerate")


@app.function(gpu="L4", image=image, timeout=1800)
def translate(model: str, texts: list[str]) -> list[str]:
    """On the GPU: translate each Twi text to English with one NLLB model, one text at a time.

    The model is loaded in float16 (half precision) and each output is at most 80 new tokens.

    Args:
        model: the Hugging Face model name.
        texts: the Twi questions.

    Returns:
        The English translations, in the same order.
    """
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model, src_lang="twi_Latn")
    net = AutoModelForSeq2SeqLM.from_pretrained(model, torch_dtype=torch.float16).to("cuda").eval()
    out = []
    for t in texts:
        enc = tok(t, return_tensors="pt").to("cuda")
        gen = net.generate(**enc, forced_bos_token_id=tok.convert_tokens_to_ids("eng_Latn"), num_beams=4, max_new_tokens=80)
        out.append(tok.batch_decode(gen, skip_special_tokens=True)[0])
    return out


@app.local_entrypoint()
def main():
    """On the laptop: send the questions to each model on Modal and write its _raw.tsv file."""
    here = Path(__file__).parent
    qs = [q for q in csv.DictReader(open(here / "questions.csv", encoding="utf-8")) if q["twi"].strip()]
    for name, model in MODELS.items():
        en = translate.remote(model, [q["twi"] for q in qs])
        (here / f"{name}_raw.tsv").write_text("".join(f"{q['qid']}\t200\t{json.dumps(e)}\n" for q, e in zip(qs, en)), encoding="utf-8")
        print(name, *[f"{q['qid']}: {e}" for q, e in zip(qs, en)], sep="\n")
