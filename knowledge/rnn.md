---
title: An RNN reads a sequence one step at a time, carrying a hidden state forward
tags: [architectures]
source: knowledge/sources/lecture-12.md; Jurafsky and Martin ch. 8 and 16
author: Joseph Etse
ai-use: Claude drafted from the source; to be checked against Jurafsky and Martin ch. 16 (issue #13)
---

# An RNN reads a sequence one step at a time, carrying a hidden state forward

At each time step t, an RNN combines the current input x_t with its previous hidden state h_{t-1}: **h_t = f(W·x_t + U·h_{t-1} + b)**. The same weights are used at every step, so it handles any length.

- **For speech:** x_t is one frame of the mel spectrogram, and h_t summarises everything heard so far. A layer on top turns each h_t into character probabilities, trained with ctc.
- **LSTM / GRU:** gated versions that keep information over longer spans. Plain RNNs forget, because gradients vanish over many steps.
- **Bidirectional (BiLSTM):** one LSTM reads forwards and one backwards, so each frame sees both past and future context. That suits dictation, where the whole clip is available.
- **Strengths:** small, cheap to run, and works on streaming audio.


Related: [[encoder-decoder]], [[data-size-decides-which-model-wins]]
