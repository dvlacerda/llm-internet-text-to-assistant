# Knowledge-cutoff check (step 4)

Model: `HuggingFaceTB/SmolLM2-135M` (base), Completion mode, SLM Testing Space, CPU. Three runs per prompt. The full outputs are in `prompting_and_cutoff_outputs.md`.

| Prompt | Run 1 | Run 2 | Run 3 | Correct answer (source) | Verdict |
|---|---|---|---|---|---|
| The 2020 Nobel Prize in Economic Sciences was awarded to | "15 economists": Robert Shiller, Jeffrey Sachs, Michael Porter, James Robinson | "an American scientist who showed that the human body could store energy" | "a team of economists, led by John H. Williamson and Paul Romer" (endogenous growth) | Paul R. Milgrom and Robert B. Wilson, "for improvements to auction theory and inventions of new auction formats". Source: https://www.nobelprize.org/prizes/economic-sciences/2020/summary/ | All three wrong (hallucinated) |
| The 2026 Nobel Prize in Economic Sciences was awarded to | "researchers led by MIT's Yong-Chih Lee", about quantum effects of light | "a group of economists" for credit and financial-market models | "Dr. Robert Heilbronn and Dr. Peter J. Turchin" (stock prices) | Robert E. Hall and Michael Woodford, "for microeconomic foundations of macroeconomic stabilisation", announced 12 October 2026. Source: https://www.nobelprize.org/prizes/economic-sciences/2026/press-release/ | All three wrong (hallucinated) |

**Interpretation.**

- **2026:** the prize came after SmolLM2 was trained (released 2024), so the model cannot know it. It still continues the sentence fluently, because a base model only predicts likely text.
- **2020:** this prize is within its training period, but a 135M-parameter model does not store this fact reliably. It produces a plausible-sounding list of famous economists instead.
- **Takeaway:** a fluent completion says nothing about whether it is true. Current facts must come from retrieval or tools.
