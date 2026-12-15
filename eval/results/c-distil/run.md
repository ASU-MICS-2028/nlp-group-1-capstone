---
title: Small stance model (DeBERTa-v3-base) trained on 1,980 Haiku labels
stage: C
owner: Eric Sunu (run by Claude)
metric: "macro-F1 vs Opus on the 120 test pairs: small model 0.697 (three seeds: 0.699, 0.699, 0.693), Haiku 0.818, party-only guess 0.529, zero-shot NLI 0.523; 0.66 s a speech on a CPU, no API; US$0.22 of labels and US$2.21 of Modal"
---

# Small stance model trained on Haiku labels

- **Issue:** #83 (decision 0016)
- **Commands:**
  1. `uv run python eval/results/c-distil/sample.py` → `label.py 100` (pilot) → `label.py` (the rest) → `prepare.py`
  2. `modal volume create mp-capstone`, then `modal volume put mp-capstone data/distil/speeches.csv /in/speeches.csv`
  3. On Modal (L4), with `--cmd "export PYTHONPATH= && pip install -q sentencepiece protobuf==7.36.2 && python repo/eval/results/c-distil/train.py --data /vol/in/speeches.csv --out /vol/<run> --inputs ..."`: `distil-all` (`all`), `distil-ablation` (`no_date no_party`), `distil-ablation2` (`no_speech speech_only`). `distil-all` took three attempts, all in its log: a library clash before training (fixed by the `pip install` above), seed 1 and then a crash in the speed test (since moved to `speed.py`), and seeds 2 and 3. `distil-ablation` was stopped by its time limit during a model that `distil-ablation2` trained in full.
  4. On the same machine with the GPU hidden: `CUDA_VISIBLE_DEVICES= python speed.py --data /vol/in/speeches.csv --model /vol/distil-all/model_s1`
  5. `uv run python eval/results/c-distil/score.py > eval/results/c-distil/scores.json`; the same way `failures.py` → `failures.log` and `gaps.py` → `gaps.log`
- **Training data:** 33 speeches for each of the 15 topics under each of the four governments since 2005 (seed 83): 1,980 in all, 1,483 from the corpus and 497 from the Daily Reports, 455 MPs, 40 words or more. Every sitting day in the test set is left out. Labels by Haiku 5.5 with the app's prompt (date, government, speaker, party).
- **Model:** `microsoft/deberta-v3-base`, 3 labels, input = topic + date + government + speaker + party + speech, cut at 512 tokens. Batch 8, learning rate 2e-5, 5 epochs, three seeds. One sitting day in ten is held out (199 speeches) and picks the best epoch.
- **Test:** the 120 pairs of `c-stance`, against the Opus v3 labels. The training job got these speeches without their answers.
- **Files:** `train_pairs.csv`, `train_labels.csv`, `calls.log` (one line per Claude call), `preds/` (every model's answers on the test and held-out speeches), `scores.json`, `failures.log`, `gaps.log`, `topic_precision.log`, `distil-*.log` (the Modal logs: GPU, commit, every epoch, the CPU speed), the scripts. IDs and labels only, no speech text. The model itself (738 MB, seed 3, best on the held-out speeches) goes to the team Drive, not here.
- **Cost:** labels US$0.223 (1,980 Claude calls, none failed). Modal US$2.21 (about 3 hours of L4 in all, from its billing report), over the US$2 the issue expected: a model takes 12 minutes, not the 6 first assumed.

## Result

| Method | Macro-F1 | Accuracy | Cost per 1,000 speeches | Speed |
|---|---|---|---|---|
| Haiku 5.5, zero-shot | **0.818** | 0.825 | US$0.11 | about 1 s a call (rough: 1,880 calls, 8 at a time, in about 4 minutes) |
| **Small model, trained here** | **0.697** | 0.719 | no API cost | 0.66 s each on a CPU (2 threads) |
| Party only: governing = support, opposition = oppose | 0.529 | 0.675 | none | none |
| DeBERTa-v3-large NLI, zero-shot | 0.523 | 0.533 | no API cost | not measured |

Small model, all three seeds added up (rows: Opus, columns: the model):

| | support | oppose | neutral |
|---|---|---|---|
| support | 95 | 19 | 9 |
| oppose | 1 | 119 | 9 |
| neutral | 17 | 46 | 45 |

**Ablation: what does each input add?** The last column redraws the 120 test pairs 2,000 times (`gaps.log`).

| The model sees | Macro-F1 | Seeds | Full model minus this, middle 95% |
|---|---|---|---|
| Everything | 0.697 | 0.699, 0.699, 0.693 | |
| Speech only | 0.677 | 0.667, 0.686, 0.678 | -0.049 to +0.094 |
| No speaker or party | 0.668 | 0.645, 0.700, 0.658 | -0.034 to +0.094 |
| No date or government | 0.585 | 0.386, 0.689, 0.679 | +0.054 to +0.172 |
| No speech | 0.543 | 0.512, 0.545, 0.571 | +0.081 to +0.227 |

**Where it fails** (`failures.log`, share right):

| Group | Pairs | Small model | Small model, speech only | Haiku |
|---|---|---|---|---|
| Stance follows the party | 81 | 0.88 | 0.82 | 0.93 |
| Neutral, governing side | 19 | 0.63 | 0.49 | 0.84 |
| Neutral, opposition | 17 | 0.18 | 0.35 | 0.41 |
| Stance against the party | 3 | 0.11 | 0.67 | 0.33 |
| Speech of 350 words or fewer | 64 | 0.73 | 0.69 | 0.78 |
| Speech over 350 words | 56 | 0.71 | 0.71 | 0.88 |

## What it shows

- **A small model learns most of the task from 1,980 machine labels.** It is far above zero-shot NLI (+0.17) and clearly below Haiku (-0.12); neither gap is luck of the test set.
- **It reads the speech.** With the speech alone it keeps 0.677 of its 0.697. With everything but the speech it falls to 0.543, about the party-only guess.
- **The date, the speaker and the party add little to its score.** The date lifted Haiku from 0.79 to 0.85 (`c-stance`); here the speech-only model is within chance of the full one. The low "no date" average comes from one seed that failed (0.386: it called 88 of 120 speeches support); the other two score like the full model.
- **Told the party, it leans on the party.** Its weak spot is neutral speeches by opposition MPs, which it calls oppose (0.18 right). The speech-only model does better there (0.35) and worse on speeches that follow the party line. The scores come out level, but the mistakes differ: the full model's mistakes put MPs on their party's side. These groups are small (17 and 3 pairs), so this is a sign, not a proof. Haiku has the same weak spot (0.41), so the model may have learned it from the labels.
- **Long speeches are not where it loses most.** It reads about 350 words and still gets 0.71 of the longer ones right, against 0.73 of the shorter ones. Haiku gains on long speeches and the small model does not.
- **Attacking a colleague reads as opposing.** Reading the misses: governing-party MPs who tell a colleague off for misleading the House are called oppose by two of the three seeds although they defend the government (s059, s101). One-line questions are hard too (s067, s075). No clear sarcasm was found among the misses, so that case is untested.
- **The app should keep Haiku.** At about US$0.0001 a speech, 0.12 macro-F1 is worth more than the saving. The small model is the fallback with no key or no network.

## Limits

- 120 test pairs: gaps under about 0.1 are not clear. The 95% ranges cover the choice of test speeches, not the choice of seeds.
- The reference is Opus, not a person, and the teacher is Haiku, so the model can copy its mistakes.
- The test set has no speech from 2025 or 2026. On the 51 held-out Daily Reports speeches (nearly all from those years) the model agrees with Haiku at macro-F1 0.78 (`failures.log`), which is agreement with its teacher, not with the reference.
- The CPU time was measured on Modal, on a shared machine. DeBERTa-v3-large was not tried.
