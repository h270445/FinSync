# Runbook: the local model measurement

Prepared on 2026-12-12. The supervisor asked (2026-12-09, [feedback](../planning/supervisor-feedback.md)) for a small local OpenAI-compatible model on exactly the same 200-item categorization evaluation, compared with the cloud model on **privacy, accuracy, cost and latency**; results in the report around Dec 18. The cloud baseline is [2026-11-24-categorization-hybrid.md](results/2026-11-24-categorization-hybrid.md) (`claude-haiku-5-5`). Protocol: [dev-test-evaluation skill](../../.claude/skills/dev-test-evaluation/SKILL.md). Decisions behind the layer: [ADR 0011](../architecture/decisions/0011-llm-categorization-layer.md).

## 1. What is fixed (same as the cloud run)

| Item | Value | Why |
| --- | --- | --- |
| Dataset | `tests/data/categorization_eval.csv` (sha256 `35436663b6fa`), 200 items, dev 101, test 99 | "exactly the same 200-item evaluation" |
| Deterministic layer | dictionary `hu-1`; the same 78 records go to the LLM | only the LLM changes |
| Prompt | `llm-1` (system prompt and per-record message unchanged) | a prompt tuned for the small model would be a second variable; if one is tried later, it is tuned on dev only and gets a new prompt version and its own report |
| Samples | 5 per record, share of the top category as confidence | same confidence definition |
| Threshold rule | highest dev coverage with at most 5 % wrong settled answers, ties to the higher threshold | ADR 0011; the local model gets **its own** threshold, chosen on dev only |
| Output | JSON schema with the nine categories plus `unknown` (`response_format: json_schema`) | grammar-constrained decoding on Ollama, LM Studio and llama.cpp |
| Sampling | the server's default for the model (it is recorded, see step 5) | the five samples must vary for the share to mean anything |

**The models are chosen before any run.** If two local models are measured, both reports are published and quoted; the thesis does not pick the one that looks better on test.

## 2. Runtime and model candidates

**Runtime: Ollama** (Windows installer or `winget install Ollama.Ollama`). It serves an OpenAI-compatible API at `http://localhost:11434/v1`, supports `response_format` with a JSON schema, pins a model by tag and digest, and is scriptable, so a Remote Control session can drive it. LM Studio (`http://localhost:1234/v1`) works the same way with the runner and is the fallback if the author prefers a GUI.

Candidates (small, instruction-tuned, permissive licences; vendor-reported benchmarks only, so the measurement decides). Check the exact Ollama tag on [ollama.com/library](https://ollama.com/library) on the day and record it with its digest:

| Role | Model | Size at 4-bit | Notes |
| --- | --- | --- | --- |
| Primary | Gemma 4 E4B | about 7–10 GB download, 12–16 GB RAM comfortable | good multilingual (Hungarian) text; no thinking mode to switch off |
| Second (if time) | Qwen3.5 4B | about 3.5–4 GB | strong for its size; has a thinking mode, which must be off (step 4 smoke test) |
| Low-memory fallback | Qwen3.5 2B or Phi-4 Mini 3.8B | about 2.5–3 GB | only if the primary does not fit; Phi-4 Mini is weaker in Hungarian |
| Step-up (optional, GPU ≥ 8 GB) | Qwen3.5 9B | about 7 GB | shows whether size closes the gap; a separate report |

Source for sizes: [PromptQuorum, small local LLM models](https://www.promptquorum.com/local-llms/small-local-llm-models) (updated 2026-10-18), [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility), [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [LM Studio structured output](https://www.lmstudio.ai/docs/developer/openai-compat/structured-output) (warns that some models under 7B do not follow a schema, hence the smoke test).

**Hardware.** A 4B model at 4-bit needs about 4–5 GB free memory plus the context. With an NVIDIA GPU of 6 GB or more it runs fully on the GPU; CPU-only with 16 GB RAM also works, only slower. One call is about 870 input tokens and a few output tokens (cloud run: 317,905 in, 4,394 out over 365 calls); the system prompt is the same in every call, so the server's prompt cache helps after the first call. 390 calls (78 records × 5) should take minutes on a GPU and well under an hour on a CPU.

## 3. Install and pull (author, on the Windows machine)

```powershell
winget install Ollama.Ollama          # or the installer from ollama.com
ollama pull <primary tag>             # for example the Gemma 4 E4B tag from the library page
ollama list                           # note the tag and the ID (digest)
ollama show <tag>                     # note the quantization, context length and parameters (temperature)
```

Keep Ollama on `localhost` (its default): it has no authentication. Never expose the port to the internet.

## 4. Smoke test and preflight (free, no dataset item)

```powershell
cd C:\Users\User\StudioProjects\FinSync
git pull; pip install -r requirements.txt
curl http://localhost:11434/v1/models
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --cache <cache file> --preflight
```

Before the run, send one made-up record (not from the dataset) through the client:

```powershell
python -c "from finsync.categorization.llm import *; c = OpenAICompatibleClient('http://localhost:11434/v1', '<tag>'); r = c.complete(SYSTEM_PROMPT, user_prompt('PEKSEG KFT', 'kifli', '450', 'HUF')); print(repr(r.text), r.seconds)"
```

Check that the answer is JSON like `{"category": "groceries"}` with no thinking text and no empty content. An empty answer or a cut-off one means the model's thinking mode is on or the model ignores the schema: switch it off or use the next candidate. A thinking model would also make the latency numbers incomparable.

Warm the model up once (`ollama run <tag> "hi"`) so the first measured call does not include loading the model into memory; otherwise the worst-case latency shows the load time.

**Cache file name:** the default name contains the model name, and an Ollama tag contains `:`, which is not allowed in a Windows file name (NTFS would silently write an alternate data stream). Until the runner cleans the name (see section 7), always pass `--cache docs/evaluation/results/llm-cache/categorization-<tag with : replaced by -->-llm-1.json`.

## 5. Run

```powershell
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --cache <cache file> --call-llm `
    --out docs/evaluation/results/<YYYY-MM-DD>-categorization-hybrid-<model>.md
```

The runner categorizes dev, chooses the threshold from dev alone, then categorizes test once, exactly as in the cloud run. Every answer goes into the cache file as it arrives. Close heavy programs during the run and do not use the machine for other work, so the latency numbers are clean.

Record next to the report (until the runner writes it into the header, section 7): Ollama version (`ollama --version`), model tag and digest, quantization, context length, the default temperature from `ollama show`, CPU, GPU and VRAM, RAM, and whether the model ran fully on the GPU (`ollama ps`).

## 6. Reproducibility check and commit

```powershell
python -m finsync.evaluation.hybrid --model <tag> --cache <cache file> --out $env:TEMP\again.md   # cache only, no calls
python -m unittest discover -s tests
```

The two reports must be equal apart from the date and the new-call count. The committed report comes from a clean tree (`git describe` without `-dirty`). Then add a row to [README.md](README.md) and let the author read the report before it is quoted (checkpoint 3 of the skill).

## 7. Gaps in the runner found while preparing

The runner already supports a local server (`--base-url`, `OpenAICompatibleClient`, `FINSYNC_LLM_API_KEY`), records per-call latency and caches every answer. Before the run, these small changes would make the local report as defensible as the cloud one; each is a few lines with a test:

1. **Safe cache file name:** replace `:`, `/` and `\` in the model name in `default_cache()`.
2. **Full command in the header:** the report's *Command* line leaves out `--base-url`, `--model` and `--cache`, so the local report would not say how to reproduce it.
3. **Setup line in the header:** a `--setup "<runtime, version, quantization, hardware>"` option written into the report, because the report file is never edited after it is committed.
4. **Warm-up call:** one uncached, unreported call before the first measured one, so model loading is not counted as latency.
5. **Preflight for a local server:** check that `/models` answers and lists the model, and run the one-record smoke test of step 4 (free locally).
6. **Cost of a local model:** the runner prints `n/a` because there is no price per token. The comparison states the marginal API cost as zero and adds an energy estimate: total measured call time × the machine's power draw under load × the electricity price, with the assumed wattage and price written out. The hardware cost is named but not amortised, since the machine already exists.

## 8. The comparison (after the run)

One table, cloud and local side by side, built from the two committed reports only:

| Axis | Cloud (`claude-haiku-5-5`) | Local (`<model>`) | Source |
| --- | --- | --- | --- |
| Privacy | merchant, description and amount of 78 of 200 records leave the server (to Anthropic) | nothing leaves the machine | design, ADR 0011 |
| Accuracy | test coverage 79.8 %, settled accuracy 93.7 %, 5 wrong settled | from the local report | section 2 of each report |
| Accuracy, fair group | merchant not in dictionary: test coverage 74.4 %, 100 % | from the local report | section 4 |
| Latency | median 0.98 s per call, worst 2.56 s | from the local report | section 5 |
| Cost | USD 0.034 for 78 records (USD 0.017 per 100 records) | USD 0 API cost, energy estimate | section 5 and section 7 item 6 |

The wrong settled answers of both models are compared by item id (section 6 of each report): the thesis already argues that mixed-assortment supermarkets cannot be settled from card text, and the local model either confirms that or adds new kinds of error.
