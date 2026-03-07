# Day 6 Plan — Evaluation & Improvements

## Goal
Improve answer quality and relevance through tuning and safeguards — not just functionality.

## Tasks

### 1. Add "I don't know" fallback
- Update the prompt to explicitly instruct the LLM to say "I don't have enough information" when the context is insufficient
- Test with off-topic queries (e.g. "What is the best pizza?") to confirm fallback triggers
- Consider adding a similarity distance threshold: if the top-k results are all above a certain distance, skip LLM and return a canned fallback response

### 2. Tune retrieval (top-k)
- Test with `k = 3`, `k = 5`, `k = 10`
- Evaluate: does more context improve answers, or introduce noise?
- Document the chosen value and reasoning in `docs/days/day-6.md`

### 3. Tune the prompt
- Experiment with prompt wording:
  - More explicit grounding instructions ("Only use the provided excerpts")
  - Ask the LLM to cite which paper each claim comes from
- Compare answer quality across prompt variants

### 4. Test with realistic queries
Run at least 5 diverse test queries and evaluate:
- Is the answer grounded in the retrieved papers?
- Is the answer factually consistent with the abstracts?
- Does it correctly fall back when context is weak?

Example queries:
- "What are the limitations of active learning in data streams?"
- "How is machine learning used in official statistics?"
- "What is the DOME framework?"
- "Explain energy landscape methods for ML interpretability"
- "What is the best pasta recipe?" (should trigger fallback)

### 5. Document tuning decisions
- Record what was tried and what was kept in `docs/days/day-6.md`

## Verification
- All 5 test queries return sensible responses
- Off-topic query triggers the fallback
- Chosen `k` and prompt are documented with rationale
