---
title: "Lecture 13: Prosit 2 demos (backend-builder agents); feedback and viva expectations"
source: Lecture 13 recording (Week 11; exact date not in the recording file)
author: NLP Group 1
ai-use: Claude summarised from the recording file's own summary section plus targeted reads of the transcript, not a full read; check before citing
---

# Lecture 13: Prosit 2 demos; feedback and viva expectations

## In one paragraph
Three groups presented their Prosit 2 systems: agents that let a non-developer describe a backend in plain words and get a working API. Our group (Group 1) showed a single-agent Claude builder. A second group used Gemini through Google's agent kit, and a third built a multi-agent "team" (requirements, architect, coder, tester, with an orchestrator). The instructor judged all three solid and liked the variety of approaches. He asked several questions that matter for the final project: whether a design choice is grounded in the literature, and whether a metric really measures correctness. He said the viva will test lower-level understanding of what each group built. He announced that both quizzes would be held on Thursday and that the final project would be released the following week.

## Key ideas, explained simply
- **Ground design choices in the literature.** Our group chose one agent over several because it cost less and kept context better than passing outputs between agents in sequence. The instructor accepted the cost argument, not the sequencing one. He noted that other teams found multi-agent setups better and cheaper, which might point to an implementation flaw, and urged us to back such choices with literature. *For the final project:* the 15% literature review should justify each pipeline choice, not just list papers.
- **A metric must measure what you claim.** For the Gemini group, he questioned whether a build marked "passed" proves the API is correct, since a "done" status says nothing about whether the right API was built. *For the final project:* faithfulness, citation accuracy and linking accuracy must check the actual output against ground truth, not a self-reported status.
- **Cost-awareness is valued.** He praised our cost analysis (Sonnet at about a third of Opus's cost for close quality), saying enterprises care about it. *For the final project:* report the GPU and API cost of each stage (decision 0006).
- **Clear architecture helps the viva.** He called the Gemini group's architecture explanation its strongest part and said a clear split into components with well-defined roles should help in the viva. *For the final project:* the pipeline-stage split (decision 0001) gives each member one component to defend.
- **Security testing and limits count.** He liked the security tests (attacks blocked in a sandbox, prompt injection). Unprotected endpoints were accepted as demo scope.
- **Retrieval numbers from our own Prosit 2:** dense MiniLM embeddings found the right recipe in the top 3 about 95% of the time, against about 74% for BM25. This is a useful prior for slot R, not a result for the Hansard.

## Assignments, deadlines, grading
- Both quizzes are on Thursday (decision made in class).
- The final project is released next week.
- The viva checks lower-level understanding of each group's system.
- The instructor asked for a workspace meeting link to avoid call cut-offs (logistics).

## Relevance to the final project
Literature-grounded choices and metrics that truly measure correctness are exactly what the 15% literature review and the 50% solution-and-evaluation sections grade. The viva will probe each stage at the code level, so every owner must be able to explain their stage without AI.

## Likely viva questions
- *Why did you choose this retriever, model or design, and what literature supports it?* Name the paper and the result it reports.
- *How do you know your metric measures correctness?* Explain what is compared against what (for example, each claim against its cited utterance).
- *What did each stage cost to run?* Give the GPU hours and API spend from `eval/results/`.
