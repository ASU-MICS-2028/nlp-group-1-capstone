---
title: Guessing stance from the speaker's party alone does as well as zero-shot NLI
tags: [C, stance, baseline]
source: "issue #83; eval/results/c-distil/"
author: Eric Sunu
ai-use: Claude Code noticed the pattern in the labels, wrote the scorer and drafted this note; the scorer reproduces the published Haiku and NLI scores
---

# Guessing stance from the speaker's party alone does as well as zero-shot NLI

**Question:** how well can we guess a speech's stance toward the government without reading the speech?

**Options compared and how:** the same 120 test pairs, scored against the same Opus labels. "Party only" says support if the speaker's party governs on that date, oppose if not, and never says neutral.

| Option | Macro-F1 | Accuracy |
|---|---|---|
| Haiku 5.5, zero-shot | 0.818 | 0.825 |
| Party only, speech not read | 0.529 | 0.675 |
| DeBERTa-v3-large NLI, zero-shot | 0.523 | 0.533 |

**Winner and why:** Haiku, by a wide margin. The useful part is the middle row: in Ghana's Parliament the party nearly fixes the side (no opposing speech in the test set came from the governing party, and only 3 supporting ones came from the opposition). Any stance model that is told the party should be compared with this guess, not only with zero-shot NLI.

**Limits:** 120 pairs, so a gap under about 0.1 is not clear. The reference is Opus, which was told the party too, so some of this agreement may come from Opus leaning on it.

Related: [[higher-topic-score-more-often-right]]
