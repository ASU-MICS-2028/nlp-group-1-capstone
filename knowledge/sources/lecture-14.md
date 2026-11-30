---
title: "Lecture 14: The speech recognition pipeline (frames, features, CTC, LM rescoring, encoder-decoder, self-supervised pretraining); final project logistics"
source: Lecture 14 recording (Week 12; exact date not in the recording file). The file named Lecture 15 is byte-identical to Lecture 14, so it is not summarised separately.
author: NLP Group 1
ai-use: Claude summarised from the recording file's own summary section plus targeted reads of the transcript, not a full read; check before citing
---

# Lecture 14: The speech recognition pipeline; final project logistics

## In one paragraph
The instructor opened by checking whether the final project brief was clear. Nobody had questions, and he said they could come up as the work goes. He reminded the class that the final project is 40% of the grade and "process" at most 10%, so students must make their own time trade-offs, and he confirmed (when asked) that the project needs approval, as the brief says. He then walked through the speech recognition pipeline: turning audio into overlapping frames, extracting features (MFCC or a learned CNN), the CTC approach and its blank token, rescoring with a language model, encoder-decoder models, and self-supervised pretraining such as wav2vec. The class voted to skip a CNN deep dive and use the rest of the time for project work. He stayed online to answer questions.

## Key ideas, explained simply
- **Audio to frames.** Audio is sampled for amplitude: 16 kHz means 16,000 numbers a second, so 5 seconds is 80,000 numbers. A frame is about 25 ms of samples (about 400 numbers) turned into one vector, and frames shift by about 10 ms, so they overlap. The overlap captures how sounds flow into each other.
- **Features.** Keep the characteristics relevant to the prediction. MFCCs use a Fourier transform to move from the time domain to the more discriminative frequency domain (the mel spectrum). The alternative is to let a neural network, usually a CNN, learn the features from raw frames. Cleaning (very short files, missing transcripts, gibberish) is a separate, earlier step.
- **CTC.** Speech to text maps a long input (say 50 vectors) to a short output (5 characters for "Hello"). CTC predicts a character per frame, then collapses repeats. Naive collapsing breaks double letters and silence, so CTC adds a learned **blank** token and never collapses across it.
- **Language-model rescoring.** When words sound the same, the acoustic model cannot decide, so a language model rescores the candidates. His example: acoustic scores of 0.85 for "Josef" and 0.7 for a Ghanaian spelling of the name, but an LM trained on Ghanaian names prefers the Ghanaian spelling (0.6 against 0.3), which wins overall. With no context, the LM falls back on word frequency.
- **Encoder-decoder.** An encoder (RNN, LSTM or transformer) compresses the frames; a decoder emits one character at a time until end-of-sentence. Its candidates can also be rescored by an LM. Word error rate is the metric, left for students to read.
- **Self-supervised pretraining.** Paired audio and transcripts are scarce, but unlabelled audio is plentiful. Fine-tuning a pretrained model such as wav2vec on your data beats training from scratch for low-resource languages. The textbook mentions another such model (the name is unclear in the recording).

## Assignments, deadlines, grading
- **Final project:** worth 40%, "process" at most 10% of it; students decide their own time trade-offs.
- **Approval is required**, as stated in the brief.
- Class time after the lecture is project work; the instructor stays online, and a student texts him if a question goes unanswered.

## Relevance to the final project
The logistics part applies directly: we need approval (issue #4), and the grade rewards the solution and its evaluation far more than process. The speech content matters only for the optional stretch of transcribing Parliament's video with Whisper. LM rescoring by local names is a reminder that Ghanaian names are hard for general models, which matters for speaker linking (slot D).

## Likely quiz or viva questions
- *Why does CTC need a blank token?* Without it, double letters and silences collapse wrongly ("Hello" becomes "Helo").
- *Why rescore with a language model?* Words that sound the same cannot be told apart acoustically; an LM picks the likelier one in context.
- *Why fine-tune a pretrained model instead of training from scratch?* Labelled speech is scarce; self-supervised pretraining learns from plentiful unlabelled audio.
