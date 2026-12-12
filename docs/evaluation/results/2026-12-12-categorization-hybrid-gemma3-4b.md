# Categorization evaluation: hybrid categorizer (dictionary + LLM + abstention)

- Code: commit `v0.2.0-144-g19e2ae0`, dictionary `hu-1`, prompt `llm-1`
- Command: `python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model gemma3:4b --setup "Ollama 0.40.21 (winget), gemma3:4b 68ceab7e468a, Q4_K_M, ctx 4096, temperature 1 (model default), i5-12450H, RTX 3050 Laptop 6 GB, 7.9 GB RAM, 100% GPU, model loaded before the run"`
- Dataset: `tests/data/categorization_eval.csv` (sha256 `a514e33d4f79`), 200 items, dev 101, test 99
- LLM: `gemma3:4b`, 5 samples per record, JSON schema output (Anthropic API: effort `low`, no temperature, current models do not take one; an OpenAI-compatible server: its default sampling); answers cached in `docs/evaluation/results/llm-cache/categorization-gemma3-4b-llm-1.json`; 365 new calls in this run; report date 2026-12-12
- Provider: OpenAI-compatible server at `http://localhost:11434/v1`; before the first measured call of a run with new calls, one uncached warm-up call with a made-up record (not counted), so loading the model is not measured as latency
- Setup: Ollama 0.40.21 (winget), gemma3:4b 68ceab7e468a, Q4_K_M, ctx 4096, temperature 1 (model default), i5-12450H, RTX 3050 Laptop 6 GB, 7.9 GB RAM, 100% GPU, model loaded before the run
- Group merchant rules: none (the dataset has no group), so the deterministic layer is the built-in dictionary.

## Decision rule (fixed before the run)

The LLM is asked only for records where the dictionary gives nothing or only a `low` answer. Its confidence is the share of the 5 samples that name the most frequent category. A record is *settled* when the dictionary answers `high` or the LLM share reaches the threshold; otherwise it is *Bizonytalan* (uncertain) and keeps a suggestion that a member confirms. Rule: the highest coverage at which at most 5% of the settled dev answers are wrong; ties go to the higher threshold; if no threshold meets the target, the highest threshold is used. The test split was categorized only after the threshold was chosen and did not influence it.

## 1. Coverage-accuracy curve (dev split)

| Threshold | Coverage (settled) | Accuracy of settled | Wrong and settled | Bizonytalan |
| --- | --- | --- | --- | --- |
| dictionary alone | 58.4% | 100.0% | 0 | 42 |
| 0.20 | 89.1% | 77.8% | 20 | 11 |
| 0.40 | 86.1% | 79.3% | 18 | 14 |
| 0.60 | 85.1% | 80.2% | 17 | 15 |
| 0.80 | 84.2% | 81.2% | 16 | 16 |
| 1.00 | 83.2% | 82.1% | 15 | 17 |

Chosen: **1.00**. No threshold met the 5% target on dev, so the highest was used.

## 2. Dev and test at the chosen threshold, next to the baselines

| Method | Split | Items | Coverage (settled) | Accuracy of settled | Wrong and settled | Bizonytalan | Accuracy of shown category |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rule-based baseline | dev | 101 | 100.0% | 13.9% | 87 | 0 | 13.9% |
| Rule-based baseline | test | 99 | 100.0% | 13.1% | 86 | 0 | 13.1% |
| Dictionary layer alone | dev | 101 | 58.4% | 100.0% | 0 | 42 | 76.2% |
| Dictionary layer alone | test | 99 | 63.6% | 100.0% | 0 | 36 | 76.8% |
| Hybrid @ 1.00 (chosen on dev) | dev | 101 | 83.2% | 82.1% | 15 | 17 | 70.3% |
| Hybrid @ 1.00 (chosen on dev) | test | 99 | 81.8% | 84.0% | 13 | 18 | 70.7% |

*Accuracy of shown category* counts every record with the category the app would show, settled or suggested (`uncategorized` counts as wrong). The rule-based baseline is the keyword categorizer of the [Nov 8 report](2026-11-08-categorization-rules.md).

## 3. Test split by scenario (chosen threshold)

| Scenario | Items | Coverage | Accuracy of settled | Wrong and settled | Bizonytalan |
| --- | --- | --- | --- | --- | --- |
| clear_merchant | 23 | 100.0% | 100.0% | 0 | 0 |
| mixed_merchant | 21 | 71.4% | 26.7% | 11 | 6 |
| mixed_with_detail | 13 | 100.0% | 100.0% | 0 | 0 |
| unfamiliar_merchant | 21 | 85.7% | 94.4% | 1 | 3 |
| hungarian_description | 11 | 100.0% | 100.0% | 0 | 0 |
| cryptic_text | 10 | 10.0% | 0.0% | 1 | 9 |

## 4. Overlap of the dictionary and the dataset

The dictionary was written from general knowledge, but it names the same large Hungarian chains as the synthetic dataset, so its numbers on records with a known merchant are optimistic. Records whose merchant (or description, without a merchant) is a dictionary merchant are reported apart:

| Group | Split | Items | Coverage | Accuracy of settled | Wrong and settled |
| --- | --- | --- | --- | --- | --- |
| merchant in dictionary | dev | 74 | 91.9% | 77.9% | 15 |
| merchant not in dictionary | dev | 27 | 59.3% | 100.0% | 0 |
| merchant in dictionary | test | 60 | 90.0% | 79.6% | 11 |
| merchant not in dictionary | test | 39 | 69.2% | 92.6% | 2 |

## 5. Latency and cost of the LLM layer

- Records sent to the LLM: 78 of 200 (42 dev, 36 test), 390 answers, 365 distinct calls (records with the same text share cached answers)
- Latency per call: median 0.27 s, worst 0.50 s
- Latency per record (5 calls one after another): median 1.48 s, worst 1.71 s; the calls are independent, so in parallel a record takes about one call's time
- Tokens: 148015 in, 2724 out
- Cost: n/a in total, n/a per record sent to the LLM, n/a per 100 records of this mix (prices of 2026-11-03)

Latency and token counts are those of the first, uncached call of each answer.

## 6. Wrong and settled answers (test split, chosen threshold)

| Item | Scenario | Merchant | Description | True | Given | Source |
| --- | --- | --- | --- | --- | --- | --- |
| C0018 | mixed_merchant |  | VÁSÁRLÁS KÁRTYÁVAL DM DROGERIE 0855 | household | groceries | llm |
| C0030 | mixed_merchant | Rossmann | Rossmann | household | groceries | llm |
| C0050 | mixed_merchant |  | VÁSÁRLÁS KÁRTYÁVAL TESCO ÁRUHÁZ 41021 | entertainment | groceries | llm |
| C0070 | mixed_merchant | eMAG | eMAG | entertainment | household | llm |
| C0088 | mixed_merchant |  | TESCO Áruház 41021 | household | groceries | llm |
| C0090 | unfamiliar_merchant |  | DR NAGY FOGASZATI REND | health | other | llm |
| C0096 | mixed_merchant |  | LIDL 0231 | clothing | groceries | llm |
| C0098 | mixed_merchant |  | SPAR Magyarország Kft. | other | groceries | llm |
| C0106 | mixed_merchant |  | DM DROGERIE 0855 | household | groceries | llm |
| C0131 | mixed_merchant |  | DM DROGERIE 0855 | health | groceries | llm |
| C0140 | mixed_merchant |  | VÁSÁRLÁS KÁRTYÁVAL AUCHAN SOROKSAR | entertainment | groceries | llm |
| C0153 | cryptic_text |  | VÁSÁRLÁS KÁRTYÁVAL SIMPLEP*7731 BUDAPEST | eating_out | groceries | llm |
| C0183 | mixed_merchant |  | VÁSÁRLÁS KÁRTYÁVAL DM DROGERIE 0855 | household | groceries | llm |
