---
title: Khaya result in the report and README
owner: Joseph Delali Kodzo Etse.
issue: "#123"
pr: "#125"
ai-use: Claude Code updated the sentence, the animation and the GIF from the merged Khaya result.
---

# Khaya result in the report and README

## What changed

The report (section 3.3) and the README now give Khaya's measured result (0.30 same top 3 against Opus 0.60) instead of "not measured", with the caveat that the test only checks whether a short question keeps its search words. The README's Twi animation is re-rendered with Khaya's bars. The report was rebuilt to the team Drive (still 10 pages).

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code updated the sentence, the animation and the GIF from the merged Khaya result.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the report sentence, re-rendered the clip and GIF, rebuilt the report.
- What I did myself: approved the change and the wording's scope.
- How I checked the AI's part: the numbers match eval/results/t-twi/scores.json; the GIF's last frame shows 0.30 and 0.53.

## Produced

- report/03-solution-and-evaluation.md, docs/media/twi.gif
