---
title: "MeMo: Memory as a Model (Quek et al., 2026) - what it does, Table 2 checked, what it means for us"
source: "Quek, Lee, Leong, Verma, Prakash, Chen, Low, Rus, Solar-Lezama. MeMo: Memory as a Model. arXiv 2605.15156v2, 20 May 2026 (v1 14 May). https://arxiv.org/abs/2605.15156 (PDF read in full, 29 pages with appendices)"
author: NLP Group 1
ai-use: Claude read the arXiv PDF and wrote this note; every number was copied from the PDF text, Table 2 row by row. Joseph to check Table 2 against the PDF before citing it
---

# MeMo: Memory as a Model

## In one paragraph

MeMo stores a document collection in the **weights of a small "memory" model** instead of in a search index. A large "generator" LLM turns the documents into many question-answer pairs ("reflections"); the small model is fine-tuned on those pairs until it can answer questions about the documents **without seeing them**. At question time a frozen, possibly closed "executive" LLM (Qwen2.5-32B or Gemini-3-Flash in the paper) breaks the user's question into small sub-questions, asks the memory model each one, and writes the final answer from the replies. The executive is never fine-tuned, so any API model can be used. On three multi-hop benchmarks it beats BM25, dense retrieval and graph RAG, but it gives **no citations**: the answer cannot be traced to a document.

## How it works

**1. Building the training data (a five-step pipeline, Alg. 1, Sec. 4.1).** The generator (Qwen2.5-32B-Instruct, run with vLLM) reads each document chunk and:
1. **Extracts facts** twice: *direct* QA pairs (what the text states) and *indirect* ones (what can be inferred).
2. **Consolidates**: merges related pairs from the same chunk into multi-fact questions.
3. **Verifies and rewrites**: each pair must make sense alone ("What did they propose?" is rewritten with the names filled in or dropped).
4. **Entity surfacing**: questions that describe an entity and ask who or what it is, to fight the "reversal curse" (a model that learnt "A is B" often cannot answer "who is B?").
5. **Cross-document synthesis**: over a group of related chunks, pairs that need facts from several documents ("converging clues", "parallel properties").

No document IDs are put in the pairs, on purpose, so the memory model cannot learn shortcuts (Sec. 4.1). This is also why it cannot cite.

**2. Training the memory model (Sec. 4.2, App. F, O).** Supervised fine-tuning, loss on the answer tokens only, question in, answer out, no document. Main runs: **Qwen2.5-14B-Instruct, full SFT**, 3 epochs, lr 2e-5, constant schedule with 5% warm-up, max length 8,096, BF16, Flash Attention 2, effective batch 256-512, on H100/H200 GPUs. Ablations use Qwen2.5-1.5B-Instruct, Gemma3-1B-IT and LFM2.5-1.2B-Instruct.
- **LoRA (App. O, Tables 18-20):** all seven projections (q, k, v, o, gate, up, down), dropout 0.05, lr 2e-4; rank 8 / alpha 16 for the 1-2B models, rank 16 / alpha 32 for 14B. LoRA was **always worse than full SFT**. With Qwen2.5-32B as executive, Qwen2.5-1.5B scored 29.78 (LoRA) vs 44.11 (full) on BrowseComp-Plus, 21.84 vs 24.00 on NarrativeQA, 31.53 vs 42.90 on MuSiQue.
- **Epochs (App. K):** accuracy usually peaks at epoch 2 and then slips (overfitting; the QA pairs overlap heavily).
- **Scale of data and compute (Tables 11, App. G):** 0.66 M to 1.64 M QA pairs per benchmark (about 125 pairs per MuSiQue document). Data generation took about 150-240 H200 GPU-hours per benchmark; training the 14B model 90-180 H200 GPU-hours.

**3. Asking it (Sec. 4.4, App. J).** A fixed three-stage protocol, each stage with its own prompts, temperatures and call budget:
1. **Grounding** (1 round): the executive splits the question into atomic sub-questions; the memory model answers each separately.
2. **Entity identification** (up to 7 calls): the executive narrows down which entity the question is about.
3. **Answer seeking** (up to 8 calls): follow-up questions about that entity, then the executive writes the final answer.

Memory temperature 0.1-0.3, executive 0.4 (1.0 in stage 3). The structure matters: one single question to the memory model scored 32.56 vs 54.22 on BrowseComp-Plus (Table 16).

## Table 2, checked directly

**What it compares:** answer accuracy (%), judged correct/incorrect by Gemini-2.5-Flash-Lite through DeepEval, on three benchmarks, with two executive models. Qwen2.5-32B-I columns are the mean ± standard deviation of 3 runs; Gemini-3-F columns are one run. MeMo uses a Qwen2.5-14B-Instruct memory model (full SFT) "at the best training epoch". All methods use the corpora with distractor documents added (1×N, see Table 3). Retrieval baselines use top-k = 9. "Perfect Retrieval" gives the executive only the gold evidence documents (an upper bound). Benchmarks: BrowseComp-Plus (300 questions, 3,541 documents), NarrativeQA (293 questions over 10 long books/scripts), MuSiQue (1,000 questions, 5,296 Wikipedia paragraphs).

As printed (v2):

| Method | BrowseComp-Plus Qwen2.5-32B-I | BrowseComp-Plus Gemini-3-F | NarrativeQA Qwen2.5-32B-I | NarrativeQA Gemini-3-F | MuSiQue Qwen2.5-32B-I | MuSiQue Gemini-3-F |
|---|---|---|---|---|---|---|
| Perfect Retrieval* | 79.67 ± 1.45 | 88.33 | 51.42 ± 0.52 | 60.41 | 62.83 ± 0.90 | 73.00 |
| BM25 | 1.11 ± 0.69 | 27.00 | 10.24 ± 0.34 | 14.33 | 20.00 ± 0.30 | 23.20 |
| NV-Embed-V2 | 50.67 ± 0.33 | 57.00 | 20.59 ± 0.86 | 26.62 | 37.47 ± 0.15 | 46.60 |
| HippoRAG2 | 56.11 ± 0.51 | 66.33 | 21.39 ± 0.20 | 23.21 | 42.17 ± 0.12 | 57.00 |
| Cartridges | 0.00 ± 0.00 | - | 3.75 ± 0.11 | - | 8.57 ± 0.40 | - |
| MeMo | 54.22 ± 0.84 | 66.67 | 26.85 ± 0.39 | 53.58 | 48.30 ± 1.25 | 60.20 |

**In plain words:** MeMo is best (excluding Perfect Retrieval) in 5 of 6 columns. It is behind HippoRAG2 on BrowseComp-Plus with the Qwen executive (54.22 vs 56.11). Against **BM25, which is what our app uses**, the gap is huge, but the paper's BM25 is a weak setup (1.11% on BrowseComp-Plus with Qwen). With Gemini on NarrativeQA MeMo nearly reaches Perfect Retrieval (53.58 vs 60.41), but the "no context" score there is already 26.62 (Table 13), so Gemini partly knows these books.

**Things to be careful about when citing it:**
- "Best training epoch" means the epoch was chosen by test accuracy, which flatters MeMo a little.
- Small inconsistency: Table 20's full-SFT Qwen2.5-14B MuSiQue number (50.07) is the 0×N (no distractor) score from Table 3, while Table 2 gives 48.30 for the same model at 1×N. The App. E text also says 1.100× / 41.78% where Table 9 prints 1.128× / 41.70%.
- Gemini columns are single runs.

## Other results worth knowing

- **Distractors (Table 3, 17):** going from 0×N to 1×N distractor documents costs NV-Embed-V2 and HippoRAG2 4.8-6.2 points; MeMo moves +0.55 (BrowseComp-Plus) and -1.77 (MuSiQue), within one standard deviation. At 2×N the retrieval baselines drop up to 11.55 points (MeMo not reported at 2×N).
- **Memory size (Table 4):** 1.5B is worse than 14B but not by much with a strong executive (MuSiQue with Gemini: 59.70 vs 60.20).
- **Model family (Table 5):** Qwen 1.5B, Gemma 1B and LFM 1.2B are within a few points of each other.
- **Ablation (Table 9):** step 5 (cross-document synthesis) matters most; without it accuracy collapses (NarrativeQA 24.00 → 6.37). Step 3 (verification) *hurt* on NarrativeQA (24.00 → 28.90 without it).
- **Merging (Table 6):** training separate memories and merging them (TIES) saves a third of the compute but loses 11-19 points.

## What it claims vs RAG

- Captures cross-document links that chunk retrieval misses.
- Robust to irrelevant documents (no retriever to be fooled).
- Works with closed executives (no weights or logits needed); one memory serves any executive.
- Lookup cost does not grow with the corpus size.

## Limits (the paper's own and ours)

- **No provenance.** The impact statement says it "may obscure the provenance of retrieved information, making it harder to attribute the sources". For our app, where every claim must cite a speech, this is the main problem, and it is why decision 0001 keeps MeMo as an experiment.
- **Upfront training cost per corpus.** Hundreds of H200 GPU-hours in the paper. We have free Kaggle T4s (decision 0006), so our version is about 1,000× smaller.
- **Capacity:** a fixed-size memory model will eventually be too small for a large corpus (App. B).
- **Step 5 cost grows quadratically** with group size (App. C, D); the authors subsampled distractors for this reason.
- Only English benchmarks, only up to 14B memory models, judge is an LLM.
- Code and data are said to be "in the supplementary materials"; we found no public repository link on the arXiv page, so we build a simplified version from the paper.

## Relevance to the final project

Issue #11 compares RAG (BM25 + Claude, `pipeline/answer/cited.py`) with a MeMo-style memory model on the same subset and questions. Our questions ("what did my MP say about roads?") are mostly one MP, one topic, several speeches: closer to summarising than to MuSiQue's multi-hop puzzles, so MeMo's cross-document strength may matter less, and its lack of citations matters more. Our plan (issue #10) uses the paper's LoRA settings on Qwen2.5-1.5B-Instruct, a cut-down generator pipeline run by Claude Haiku, and the paper's 0×N / 1×N distractor test. Expect LoRA on 1.5B to underperform the paper's numbers (Table 20).

## Likely quiz or viva questions

- *Why can't MeMo cite its sources, and why does that matter for this app?*
- *What is a "reflection" and why does the pipeline add entity-surfacing questions?* (Reversal curse.)
- *Why did the paper find MeMo more robust to distractor documents than RAG?*
- *What does Table 2 compare, and why is the BM25 baseline there so weak?*
- *Why did you use LoRA when the paper shows full SFT is better?* (T4 memory; Table 20 shows the cost.)
