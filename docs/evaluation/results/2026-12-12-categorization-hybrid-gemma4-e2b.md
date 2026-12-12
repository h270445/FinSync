# Categorization evaluation: hybrid categorizer (dictionary + LLM + abstention)

- Code: commit `v0.2.0-144-g19e2ae0`, dictionary `hu-1`, prompt `llm-1`
- Command: `python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model gemma4:e2b --reasoning-effort none --setup "Ollama 0.40.21 (winget), gemma4:e2b b37049369adf, Q4_K_M, ctx 4096, temperature 1 (model default), i5-12450H, RTX 3050 Laptop 6 GB, 7.9 GB RAM, 100% GPU, model loaded before the run"`
- Dataset: `tests/data/categorization_eval.csv` (sha256 `a514e33d4f79`), 200 items, dev 101, test 99
- LLM: `gemma4:e2b`, 5 samples per record, JSON schema output (Anthropic API: effort `low`, no temperature, current models do not take one; an OpenAI-compatible server: its default sampling); answers cached in `docs/evaluation/results/llm-cache/categorization-gemma4-e2b-reasoning-none-llm-1.json`; 365 new calls in this run; report date 2026-12-12
- Provider: OpenAI-compatible server at `http://localhost:11434/v1`; before the first measured call of a run with new calls, one uncached warm-up call with a made-up record (not counted), so loading the model is not measured as latency
- Reasoning: `reasoning_effort: none` sent with every call
- Setup: Ollama 0.40.21 (winget), gemma4:e2b b37049369adf, Q4_K_M, ctx 4096, temperature 1 (model default), i5-12450H, RTX 3050 Laptop 6 GB, 7.9 GB RAM, 100% GPU, model loaded before the run
- Group merchant rules: none (the dataset has no group), so the deterministic layer is the built-in dictionary.

## Decision rule (fixed before the run)

The LLM is asked only for records where the dictionary gives nothing or only a `low` answer. Its confidence is the share of the 5 samples that name the most frequent category. A record is *settled* when the dictionary answers `high` or the LLM share reaches the threshold; otherwise it is *Bizonytalan* (uncertain) and keeps a suggestion that a member confirms. Rule: the highest coverage at which at most 5% of the settled dev answers are wrong; ties go to the higher threshold; if no threshold meets the target, the highest threshold is used. The test split was categorized only after the threshold was chosen and did not influence it.

## 1. Coverage-accuracy curve (dev split)

| Threshold | Coverage (settled) | Accuracy of settled | Wrong and settled | Bizonytalan |
| --- | --- | --- | --- | --- |
| dictionary alone | 58.4% | 100.0% | 0 | 42 |
| 0.20 | 88.1% | 84.3% | 14 | 12 |
| 0.40 | 88.1% | 84.3% | 14 | 12 |
| 0.60 | 87.1% | 85.2% | 13 | 13 |
| 0.80 | 86.1% | 86.2% | 12 | 14 |
| 1.00 | 84.2% | 88.2% | 10 | 16 |

Chosen: **1.00**. No threshold met the 5% target on dev, so the highest was used.

## 2. Dev and test at the chosen threshold, next to the baselines

| Method | Split | Items | Coverage (settled) | Accuracy of settled | Wrong and settled | Bizonytalan | Accuracy of shown category |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rule-based baseline | dev | 101 | 100.0% | 13.9% | 87 | 0 | 13.9% |
| Rule-based baseline | test | 99 | 100.0% | 13.1% | 86 | 0 | 13.1% |
| Dictionary layer alone | dev | 101 | 58.4% | 100.0% | 0 | 42 | 76.2% |
| Dictionary layer alone | test | 99 | 63.6% | 100.0% | 0 | 36 | 76.8% |
| Hybrid @ 1.00 (chosen on dev) | dev | 101 | 84.2% | 88.2% | 10 | 16 | 76.2% |
| Hybrid @ 1.00 (chosen on dev) | test | 99 | 88.9% | 80.7% | 17 | 11 | 76.8% |

*Accuracy of shown category* counts every record with the category the app would show, settled or suggested (`uncategorized` counts as wrong). The rule-based baseline is the keyword categorizer of the [Nov 8 report](2026-11-08-categorization-rules.md).

## 3. Test split by scenario (chosen threshold)

| Scenario | Items | Coverage | Accuracy of settled | Wrong and settled | Bizonytalan |
| --- | --- | --- | --- | --- | --- |
| clear_merchant | 23 | 100.0% | 100.0% | 0 | 0 |
| mixed_merchant | 21 | 71.4% | 46.7% | 8 | 6 |
| mixed_with_detail | 13 | 100.0% | 100.0% | 0 | 0 |
| unfamiliar_merchant | 21 | 85.7% | 94.4% | 1 | 3 |
| hungarian_description | 11 | 100.0% | 90.9% | 1 | 0 |
| cryptic_text | 10 | 80.0% | 12.5% | 7 | 2 |

## 4. Overlap of the dictionary and the dataset

The dictionary was written from general knowledge, but it names the same large Hungarian chains as the synthetic dataset, so its numbers on records with a known merchant are optimistic. Records whose merchant (or description, without a merchant) is a dictionary merchant are reported apart:

| Group | Split | Items | Coverage | Accuracy of settled | Wrong and settled |
| --- | --- | --- | --- | --- | --- |
| merchant in dictionary | dev | 74 | 83.8% | 90.3% | 6 |
| merchant not in dictionary | dev | 27 | 85.2% | 82.6% | 4 |
| merchant in dictionary | test | 60 | 90.0% | 85.2% | 8 |
| merchant not in dictionary | test | 39 | 87.2% | 73.5% | 9 |

## 5. Latency and cost of the LLM layer

- Records sent to the LLM: 78 of 200 (42 dev, 36 test), 390 answers, 365 distinct calls (records with the same text share cached answers)
- Latency per call: median 0.10 s, worst 14.33 s
- Latency per record (5 calls one after another): median 0.56 s, worst 14.83 s; the calls are independent, so in parallel a record takes about one call's time
- Tokens: 147285 in, 2645 out
- Cost: n/a in total, n/a per record sent to the LLM, n/a per 100 records of this mix (prices of 2026-11-03)

Latency and token counts are those of the first, uncached call of each answer.

## 6. Wrong and settled answers (test split, chosen threshold)

| Item | Scenario | Merchant | Description | True | Given | Source |
| --- | --- | --- | --- | --- | --- | --- |
| C0017 | mixed_merchant |  | DECATHLON | entertainment | other | llm |
| C0026 | unfamiliar_merchant |  | VÁSÁRLÁS KÁRTYÁVAL DR NAGY FOGASZATI REND | health | other | llm |
| C0047 | cryptic_text |  | VÁSÁRLÁS KÁRTYÁVAL POS 00451 BUDAPEST | health | other | llm |
| C0050 | mixed_merchant |  | VÁSÁRLÁS KÁRTYÁVAL TESCO ÁRUHÁZ 41021 | entertainment | groceries | llm |
| C0070 | mixed_merchant | eMAG | eMAG | entertainment | household | llm |
| C0088 | mixed_merchant |  | TESCO Áruház 41021 | household | groceries | llm |
| C0096 | mixed_merchant |  | LIDL 0231 | clothing | groceries | llm |
| C0098 | mixed_merchant |  | SPAR Magyarország Kft. | other | groceries | llm |
| C0115 | cryptic_text |  | SZEP KARTYA ELFOG 0193 | groceries | other | llm |
| C0131 | mixed_merchant |  | DM DROGERIE 0855 | health | household | llm |
| C0143 | cryptic_text |  | SZEP KARTYA ELFOG 0193 | groceries | other | llm |
| C0153 | cryptic_text |  | VÁSÁRLÁS KÁRTYÁVAL SIMPLEP*7731 BUDAPEST | eating_out | other | llm |
| C0171 | cryptic_text |  | VÁSÁRLÁS KÁRTYÁVAL POS 00451 BUDAPEST | health | other | llm |
| C0176 | hungarian_description |  | BKV bérlet | transport | housing_utilities | llm |
| C0179 | cryptic_text |  | VÁSÁRLÁS KÁRTYÁVAL BARION*ONLINE FIZ | clothing | other | llm |
| C0180 | cryptic_text |  | PAYPAL *4029357733 | clothing | other | llm |
| C0189 | mixed_merchant |  | DECATHLON | entertainment | other | llm |
