# Evaluation

How FinSync's critical behaviour is measured, and the measured results.

| File | Contents |
| --- | --- |
| [evaluation-plan.md](evaluation-plan.md) | Methods and metrics for matching, categorization, and security and privacy |
| [datasets.md](datasets.md) | The labelled synthetic datasets: how they are generated, columns, scenarios, limits |
| [hybrid-measurement-runbook.md](hybrid-measurement-runbook.md) | The steps of the paid hybrid categorizer measurement once the API key exists: preflight, one-command run, reproducibility check |
| [local-model-runbook.md](local-model-runbook.md) | Preparation of the local OpenAI-compatible model run on the same 200 items (runtime, model candidates, hardware, steps, runner gaps, comparison table) |
| [results/](results/) | One report per measurement (`YYYY-MM-DD-<topic>.md`) with the commit id, the command that produced it and the numbers |

Results are never edited after the fact; a re-run gets a new file.

| Result | Summary |
| --- | --- |
| [2026-10-18-matching.md](results/2026-10-18-matching.md) | Dataset v1: auto-link threshold 0.85 confirmed on dev; on test the matcher removes 8 of 12 double counts with no false merge in arrival order, one false merge in reverse order |
| [2026-10-18-matching-rules-2.md](results/2026-10-18-matching-rules-2.md) | Same data, merchant score over the shorter name (`rules-2`): 0.85 kept; on test 11 of 12 double counts removed, the last one waits for review, no false merge in arrival order |
| [2026-10-29-matching-rules-3.md](results/2026-10-29-matching-rules-3.md) | Dataset v2 (v1 plus 8 neighbour-day look-alike cases): the two reverse-order fixes compared on dev, `rules-3` (both on) and threshold 0.95 chosen; on test no false merge in either order, every unlinked true pair waits for review |
| [2026-10-29-matching-rules-3-v1.md](results/2026-10-29-matching-rules-3-v1.md) | `rules-3` on dataset v1, for comparison with Oct 18: no false merge in either order on test, 4 double counts (all in review) instead of 1 |
| [2026-11-08-categorization-rules.md](results/2026-11-08-categorization-rules.md) | Categorization dataset v1, rule-based baseline with `housing` mapped to `housing_utilities`: 13.9 % on dev, 13.1 % on test; no Hungarian description is recognised; on mixed-assortment merchants the usual category would reach about 48 % |
| [2026-11-12-matching-rules-3-v3.md](results/2026-11-12-matching-rules-3-v3.md) | Dataset v3 (v2 with notification texts in Budapest time, ADR 0008): a regression check after offset-less times became Budapest time; every generated number equals the Oct 29 result |
| [2026-11-24-categorization-hybrid.md](results/2026-11-24-categorization-hybrid.md) | Hybrid categorizer (dictionary `hu-1` + LLM layer `llm-1`, five samples, abstention): threshold 0.40 chosen on dev; on test 79.8 % of records settled with 93.7 % of them right (5 wrong, all supermarket chains with a non-grocery purchase), 20 left *Bizonytalan*, against 13.1 % for the rule-based baseline; USD 0.034 for 78 records, median 1 s per call |
| [2026-12-12-categorization-hybrid-gemma4-e2b.md](results/2026-12-12-categorization-hybrid-gemma4-e2b.md) | Local `gemma4:e2b` (Ollama, thinking off) in place of the cloud model: no threshold met the 5 % target on dev, 1.00 used; on test 88.9 % settled with 80.7 % right (17 wrong, mixed merchants and cryptic codes); median 0.10 s per call, no API cost ([comparison](local-model-runbook.md#10-the-comparison-run-on-2026-12-12)) |
| [2026-12-12-categorization-hybrid-gemma3-4b.md](results/2026-12-12-categorization-hybrid-gemma3-4b.md) | Local `gemma3:4b`: target missed on dev, 1.00 used; on test 81.8 % settled with 84.0 % right (13 wrong, nearly all mixed merchants as groceries); median 0.27 s per call |
| [2026-12-12-categorization-hybrid-ministral-3-3b.md](results/2026-12-12-categorization-hybrid-ministral-3-3b.md) | Local `ministral-3:3b`: target met on dev at 1.00; on test 64.6 % settled with 100 % right (no wrong answer, but barely above the dictionary's 63.6 %); median 0.17 s per call |
