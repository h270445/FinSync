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

## 4. Preflight with smoke test (free, no dataset item)

```powershell
cd C:\Users\User\StudioProjects\FinSync
git pull; pip install -r requirements.txt
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --preflight
```

With `--base-url` the preflight checks that the server answers `/models` and lists the model, then sends one made-up record (`PEKSEG KFT` / `kifli`, not from the dataset) and checks that the answer is JSON naming one allowed category. An empty, cut-off or `<think>` answer means the model's thinking mode is on or the model ignores the schema: switch it off or take the next candidate. A thinking model would also make the latency numbers incomparable. The call is free on a local server and is not cached.

The default cache file name is made safe for Windows: `:`, `/` and `\` in the model name become `-` (an Ollama tag such as `gemma4:e4b` gives `categorization-gemma4-e4b-llm-1.json`).

## 5. Run

Collect the setup first: Ollama version (`ollama --version`), model tag and digest (`ollama list`), quantization, context length and default temperature (`ollama show <tag>`), CPU, GPU and VRAM, RAM, and whether the model runs fully on the GPU (`ollama ps` during the warm-up). It goes into the report header through `--setup`, because a committed report is never edited.

```powershell
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --call-llm `
    --setup "Ollama <version>, <tag> <digest>, <quantization>, ctx <n>, temperature <t>, <CPU>, <GPU> <VRAM>, <RAM>, 100% GPU" `
    --out docs/evaluation/results/<YYYY-MM-DD>-categorization-hybrid-<model>.md
```

Before the first measured call the runner sends one uncached warm-up call, so loading the model into memory is not counted as latency (the report header says so). It then categorizes dev, chooses the threshold from dev alone, and categorizes test once, exactly as in the cloud run. Every answer goes into the cache file as it arrives. Close heavy programs during the run and do not use the machine for other work, so the latency numbers are clean. On a slow CPU, raise the per-call limit with `--timeout 180`.

## 6. Reproducibility check and commit

The report's *Command* line is the cache-only command with every option that shapes the report (`--base-url`, `--model`, `--cache`, `--samples`, `--setup`). Run it again without `--call-llm`:

```powershell
<the Command line of the report> --out $env:TEMP\again.md      # cache only, no calls
python -m unittest discover -s tests
```

The two reports must be equal apart from the date and the new-call count. The committed report comes from a clean tree (`git describe` without `-dirty`). Then add a row to [README.md](README.md) and let the author read the report before it is quoted (checkpoint 3 of the skill).

## 7. Runner changes made for this run (2026-12-12)

The runner already supported a local server (`--base-url`, `OpenAICompatibleClient`, `FINSYNC_LLM_API_KEY`), per-call latency and the answer cache. Added at the author's request, with tests in `tests/test_llm_categorizer.py`:

1. **Safe cache file name** (`safe_name()`), unchanged for the cloud model.
2. **Full command in the header** (`reproduce_command()`); the cloud report's command stays the same, so its cache-only re-run is still identical.
3. **`--setup`** line in the header, and a provider line for a local server.
4. **Warm-up call** (`warm_up()`), uncached and not counted, only when the run makes new calls.
5. **Local preflight** (`check_local_server()`): model list and one schema answer.

Also `--timeout` for slow machines.

**Cost of a local model:** the runner prints `n/a` because there is no price per token. The comparison states the marginal API cost as zero and adds an energy estimate: total measured call time × the machine's power draw under load × the electricity price, with the assumed wattage and price written out. The hardware cost is named but not amortised, since the machine already exists.

## 8. The comparison (after the run)

One table, cloud and local side by side, built from the two committed reports only:

| Axis | Cloud (`claude-haiku-5-5`) | Local (`<model>`) | Source |
| --- | --- | --- | --- |
| Privacy | merchant, description and amount of 78 of 200 records leave the server (to Anthropic) | nothing leaves the machine | design, ADR 0011 |
| Accuracy | test coverage 79.8 %, settled accuracy 93.7 %, 5 wrong settled | from the local report | section 2 of each report |
| Accuracy, fair group | merchant not in dictionary: test coverage 74.4 %, 100 % | from the local report | section 4 |
| Latency | median 0.98 s per call, worst 2.56 s | from the local report | section 5 |
| Cost | USD 0.034 for 78 records (USD 0.017 per 100 records) | USD 0 API cost, energy estimate | section 5 and section 7 of this runbook |

The wrong settled answers of both models are compared by item id (section 6 of each report): the thesis already argues that mixed-assortment supermarkets cannot be settled from card text, and the local model either confirms that or adds new kinds of error.
