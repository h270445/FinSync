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
| Sampling | the server's default for the model (it is recorded, see section 7) | the five samples must vary for the share to mean anything |

**The models are chosen before any run** (section 4). If two local models are measured, both reports are published and quoted; the thesis does not pick the one that looks better on test.

## 2. The author's machine

MSI Thin GF63 12UDX ([manufacturer's specification](https://www.msi.com/Laptop/Thin-GF63-12UX/Specification)): 12th-generation Intel Core i5 or i7 (H series), **NVIDIA GeForce RTX 3050 Laptop GPU with 6 GB GDDR6** (up to 45 W), DDR4-3200 in two slots (shipped with 8 or 16 GB depending on the configuration, up to 64 GB), NVMe SSD. The exact CPU and RAM are read on the machine (`nvidia-smi`, `systeminfo`) and written into `--setup`. **The author's machine has 8 GB RAM** (author, 2026-12-12), so only `gemma4:e2b` is run (section 4).

Disk: about 2 GB for Ollama and about 13 GB for the three models of the fixed set; 16 GB free is enough, 20 GB comfortable. The models can live on another drive with the `OLLAMA_MODELS` environment variable (restart Ollama after setting it).

What this means: a model up to about 4–5 GB (4-bit quantization, short context) runs fully on the GPU; a larger one is split between the GPU and RAM, which still works but is slower, and needs 16 GB RAM to be comfortable. One call needs about 870 input tokens, so a 4096-token context is plenty and keeps the cache small enough for the 6 GB card.

## 3. Runtime comparison and choice

Criteria from this measurement: an OpenAI-compatible endpoint (the runner's `OpenAICompatibleClient`), JSON-schema-constrained output (`response_format`), native Windows with CUDA on the RTX 3050, scriptable from the command line (so a Remote Control session can drive it), a model pinned by tag and digest (reproducibility), control over thinking mode and GPU offload, and an open licence.

| Runtime | OpenAI-compatible API | JSON schema output | Windows + CUDA | Scripting | Model pinning | Licence | Verdict for this run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Ollama** | yes, `localhost:11434/v1` | yes (`response_format`, grammar-constrained) | native installer, automatic GPU/CPU split | full CLI (`pull`, `list`, `ps`, `show`) | tag + digest | MIT, open source | **chosen** |
| **LM Studio** | yes, `localhost:1234/v1` | yes (llama.cpp grammar for GGUF); its docs warn some models under 7B do not follow a schema | native installer, GPU offload slider | `lms` CLI, mainly GUI | file name and quantization chosen in the GUI | proprietary, free | second choice: good for looking at the model by hand and for a cross-check |
| **llama.cpp** (`llama-server`) | yes | yes (`json_schema`, GBNF grammar) | prebuilt CUDA binaries | full CLI, finest control (`-ngl` layers on GPU, `-c` context, `--reasoning-budget`) | GGUF file + hash | MIT, open source | fallback if Ollama's structured output or offload misbehaves; more manual (GGUF download by hand) |
| **Jan** | yes, `localhost:1337/v1` | through its llama.cpp engine | native installer | mainly GUI | GUI model hub | open source | adds nothing over llama.cpp for a scripted run; a chat app first |
| **GPT4All** | partial (limited server) | no JSON-schema support documented | native, CPU-oriented | mainly GUI | GUI | MIT, open source | excluded: the runner needs the schema |
| **vLLM** | yes | yes | Linux only (WSL2 on Windows), built for multi-user GPU servers; preallocates most of the GPU memory | full CLI | Hugging Face revision | Apache-2.0 | excluded: server-grade, a poor fit for a 6 GB laptop GPU |

Sources: [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility), [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [LM Studio structured output](https://www.lmstudio.ai/docs/developer/openai-compat/structured-output), [comparison of free local LLM tools, 2026](https://codersera.com/blog/best-free-local-llm-tools-2026/amp/), [Ollama vs llama.cpp vs vLLM](https://dev.to/thurmon_demich/ollama-vs-llamacpp-vs-vllm-which-should-you-use-in-2026-10gp).

**Choice: Ollama.** It is the only option that is open source, scriptable end to end, pins the model by digest and needs no manual file handling, and it already has everything the runner needs. LM Studio stays as the GUI for looking at answers by hand; llama.cpp is the fallback.

## 4. Model choice (fixed before the run)

Both models are from one family, so the comparison isolates the effect of size. The library page says Gemma 4 thinks only when the system prompt asks for it (`<|think|>`) ([Ollama library: gemma4](https://ollama.com/library/gemma4)), **but on the author's machine (Ollama 0.40.21, 2026-12-12) `gemma4:e2b` thinks by default**: the preflight's smoke test spent all 256 output tokens on thinking and returned an empty answer (see section 6). Both are multimodal; only text is used.

| Model | Ollama tag | Download (from the library page) | Fits the 6 GB GPU? | Why |
| --- | --- | --- | --- | --- |
| Gemma 4 E2B | `gemma4:e2b` | 4.6–7.5 GB | the 4-bit default should fit fully; `ollama ps` confirms | the "really small" local model: clean GPU latency |
| Gemma 4 E4B | `gemma4:e4b` | 6.6–9.5 GB | no, split between GPU and RAM (needs 16 GB RAM) | the stronger small model: what quality costs in latency on this laptop |

Both are run and both reports are published; neither is chosen on test. With the author's 8 GB RAM `gemma4:e4b` is not run; it stays a candidate for a machine with 16 GB RAM.

**Fixed set (author, 2026-12-12, before any run):** `gemma4:e2b`, `gemma3:4b` and `ministral-3:3b`, each with its own cache and report; all three are published and none is chosen on test. `llama3.2:3b` and `granite4.1:3b` stay plan B only if a model of the set fails the schema in the preflight, and the report says so.

### Further candidates (comparison and plan B, 2026-12-12)

All fit the 6 GB GPU and the author's 8 GB RAM; sizes from the Ollama library pages (checked 2026-12-12). A model enters the measurement only if it is fixed before any run; each gets its own cache and report.

| Model | Ollama tag | Size | Thinking by default | Hungarian | Licence | Role |
| --- | --- | --- | --- | --- | --- | --- |
| Gemma 3 4B | `gemma3:4b` | 3.4 GB | no | 140+ languages | Gemma Terms of Use | comparison and **first plan B**: the previous generation of the primary, larger but still on the GPU |
| Ministral 3 3B | `ministral-3:3b` | 3.0 GB | no | "dozens" of languages, Hungarian not named | Apache-2.0 | comparison: another vendor (Mistral), strong JSON and system-prompt adherence; needs Ollama 0.13.1 or newer |
| Llama 3.2 3B | `llama3.2:3b` | 2.0 GB | no | not officially supported (8 languages) | Llama licence | a widely known reference point; expected weaker on Hungarian text |
| Granite 4.1 3B | `granite4.1:3b` | 2.1 GB | not stated | not supported (12 languages, Czech the nearest) | Apache-2.0 | second plan B if the others fail the schema |
| Qwen3.5 2B / 4B | `qwen3.5:2b`, `qwen3.5:4b` | about 2.7 / 4.0 GB | **yes** | many languages | Apache-2.0 | only with a runner option that switches thinking off (`reasoning_effort` over the OpenAI-compatible API), not built |
| Phi-4 Mini | `phi4-mini` | about 2.5 GB | no | weak | MIT | not proposed |

Not fitting: `ministral-3:8b` (6.0 GB) and `gemma4:e4b` would be split between GPU and 8 GB RAM.

Disk: each extra model adds its size above, so the proposed set (`gemma4:e2b`, `gemma3:4b`, `ministral-3:3b`) needs about 13 GB for the models plus 2 GB for Ollama.

Sources: [gemma3](https://ollama.com/library/gemma3), [ministral-3](https://ollama.com/library/ministral-3), [llama3.2](https://ollama.com/library/llama3.2), [granite4.1](https://ollama.com/library/granite4.1), [qwen3.5:4b](https://ollama.com/library/qwen3.5:4b), [models by family, Dec 2026](https://hackernoon.com/qwen-ships-66-of-435-ollama-models-every-local-llm-in-one-list-grouped-by-family).

Not chosen: **Qwen3.5 4B** (`qwen3.5:4b`, about 4 GB, fits the GPU) has a thinking mode on by default, which the runner does not switch off over the OpenAI-compatible API; it would make the latency incomparable and can cut the JSON answer short. It can be a third report later if its thinking is verifiably off in the smoke test. **Phi-4 Mini** is weaker in Hungarian.

## 5. Install and pull (author, on the Windows machine)

```powershell
nvidia-smi                                   # GPU, VRAM, driver: for --setup
systeminfo | findstr /C:"Total Physical Memory" /C:"Processor"
winget install Ollama.Ollama                 # or the installer from ollama.com
[Environment]::SetEnvironmentVariable("OLLAMA_CONTEXT_LENGTH", "4096", "User")   # small cache for the 6 GB GPU; restart Ollama after
ollama pull gemma4:e2b
ollama pull gemma3:4b
ollama pull ministral-3:3b                  # needs Ollama 0.13.1 or newer
ollama list                                  # note the tag and the ID (digest)
ollama show gemma4:e2b                       # note the quantization, context length and parameters (temperature)
```

In the commands below `<tag>` is `gemma4:e2b`, then `gemma3:4b`, then `ministral-3:3b`; each gets its own cache file and report. Close the browser and heavy programs before the run: 8 GB RAM is shared by Windows, Python and Ollama.

Keep Ollama on `localhost` (its default): it has no authentication. Never expose the port to the internet.

## 6. Preflight with smoke test (free, no dataset item)

```powershell
cd C:\Users\User\StudioProjects\FinSync
git pull; pip install -r requirements.txt
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --preflight
```

With `--base-url` the preflight checks that the server answers `/models` and lists the model, then sends one made-up record (`PEKSEG KFT` / `kifli`, not from the dataset) and checks that the answer is JSON naming one allowed category. An empty, cut-off or `<think>` answer means the model's thinking mode is on or the model ignores the schema: switch it off or take the next candidate. A thinking model would also make the latency numbers incomparable. The call is free on a local server and is not cached.

The default cache file name is made safe for Windows: `:`, `/` and `\` in the model name become `-` (an Ollama tag such as `gemma4:e4b` gives `categorization-gemma4-e4b-llm-1.json`).

### Preflight on the author's machine (2026-12-12)

Ollama 0.40.21 (winget), listening on `127.0.0.1:11434` only, `OLLAMA_CONTEXT_LENGTH=4096`; i5-12450H, RTX 3050 Laptop 6 GB, 7.9 GB RAM. All three models Q4_K_M, 100 % on the GPU.

| Model | ID | Size | Default temperature | Preflight | Smoke test |
| --- | --- | --- | --- | --- | --- |
| `gemma3:4b` | `68ceab7e468a` | 3.4 GB | 1 | READY | `{"category": "groceries"}` in 9.69 s |
| `ministral-3:3b` | `f04aa1c738f6` | 3.0 GB | 0.15 | READY | `{"category": "groceries"}` in 10.81 s |
| `gemma4:e2b` | `b37049369adf` | 4.6 GB | 1 | NOT READY | empty: 256 tokens of thinking in 48 s |

Re-run after `--reasoning-effort` was added (commit `4d78261`, models loaded first, `--timeout 180`): all three READY, each answering `{"category": "groceries"}` with 100 % on the GPU: `gemma4:e2b` with `--reasoning-effort none` in 0.81 s (396 tokens in, 8 out), `gemma3:4b` in 0.81 s, `ministral-3:3b` in 0.55 s. The 10–48 s of the first preflights were the cold load and the thinking.

Lessons: on 8 GB RAM the first load of a model can take longer than the 60 s default timeout (`ReadTimeout` in the preflight), so load the model first (`ollama run <tag> ""`) or pass `--timeout 180`; close Steam, Discord and the browser, because the Ollama server stopped once with `cannot allocate memory` at 0.8 GB free RAM. `gemma4:e2b` needs its thinking switched off before it can be measured: `--reasoning-effort none` (added 2026-12-12 at the author's choice; sent only when given, gets its own cache file and is named in the report header). `ministral-3:3b`'s default temperature of 0.15 makes its five samples vary less than the Gemma models' (temperature 1); the report names it, since the protocol keeps each server's default sampling.

## 7. Run

Collect the setup first: Ollama version (`ollama --version`), model tag and digest (`ollama list`), quantization, context length and default temperature (`ollama show <tag>`), CPU, GPU and VRAM, RAM, and whether the model runs fully on the GPU (`ollama ps` during the warm-up). It goes into the report header through `--setup`, because a committed report is never edited.

```powershell
python -m finsync.evaluation.hybrid --base-url http://localhost:11434/v1 --model <tag> --call-llm `
    --setup "Ollama <version>, <tag> <digest>, <quantization>, ctx <n>, temperature <t>, <CPU>, <GPU> <VRAM>, <RAM>, 100% GPU" `
    --out docs/evaluation/results/<YYYY-MM-DD>-categorization-hybrid-<model>.md
```

Before the first measured call the runner sends one uncached warm-up call, so loading the model into memory is not counted as latency (the report header says so). It then categorizes dev, chooses the threshold from dev alone, and categorizes test once, exactly as in the cloud run. Every answer goes into the cache file as it arrives. Close heavy programs during the run and do not use the machine for other work, so the latency numbers are clean. On a slow CPU, raise the per-call limit with `--timeout 180`.

## 8. Reproducibility check and commit

The report's *Command* line is the cache-only command with every option that shapes the report (`--base-url`, `--model`, `--cache`, `--samples`, `--setup`). Run it again without `--call-llm`:

```powershell
<the Command line of the report> --out $env:TEMP\again.md      # cache only, no calls
python -m unittest discover -s tests
```

The two reports must be equal apart from the date and the new-call count. The committed report comes from a clean tree (`git describe` without `-dirty`). Then add a row to [README.md](README.md) and let the author read the report before it is quoted (checkpoint 3 of the skill).

## 9. Runner changes made for this run (2026-12-12)

The runner already supported a local server (`--base-url`, `OpenAICompatibleClient`, `FINSYNC_LLM_API_KEY`), per-call latency and the answer cache. Added at the author's request, with tests in `tests/test_llm_categorizer.py`:

1. **Safe cache file name** (`safe_name()`), unchanged for the cloud model.
2. **Full command in the header** (`reproduce_command()`); the cloud report's command stays the same, so its cache-only re-run is still identical.
3. **`--setup`** line in the header, and a provider line for a local server.
4. **Warm-up call** (`warm_up()`), uncached and not counted, only when the run makes new calls.
5. **Local preflight** (`check_local_server()`): model list and one schema answer.

Also `--timeout` for slow machines, and `--reasoning-effort` (sent as `reasoning_effort` only when given; `none` switches off a default thinking mode, needed for `gemma4:e2b`; its own cache file `categorization-<model>-reasoning-<value>-llm-1.json`).

**Cost of a local model:** the runner prints `n/a` because there is no price per token. The comparison states the marginal API cost as zero and adds an energy estimate: total measured call time × the machine's power draw under load × the electricity price, with the assumed wattage and price written out. The hardware cost is named but not amortised, since the machine already exists.

## 10. The comparison (run on 2026-12-12)

From the four committed reports only: cloud [2026-11-24-categorization-hybrid.md](results/2026-11-24-categorization-hybrid.md), local [gemma4:e2b](results/2026-12-12-categorization-hybrid-gemma4-e2b.md), [gemma3:4b](results/2026-12-12-categorization-hybrid-gemma3-4b.md), [ministral-3:3b](results/2026-12-12-categorization-hybrid-ministral-3-3b.md). Same dataset, dictionary, prompt `llm-1`, five samples and threshold rule; each threshold chosen on dev only. Test split shown.

| Axis | Cloud `claude-haiku-5-5` | `gemma4:e2b` (thinking off) | `gemma3:4b` | `ministral-3:3b` |
| --- | --- | --- | --- | --- |
| Privacy | merchant, description and amount of 78 of 200 records sent to Anthropic | nothing leaves the laptop | nothing leaves the laptop | nothing leaves the laptop |
| Threshold chosen on dev | 0.40 (5 % target met) | 1.00 (target missed) | 1.00 (target missed) | 1.00 (target met) |
| Coverage (settled) | 79.8 % | 88.9 % | 81.8 % | 64.6 % |
| Accuracy of settled | 93.7 % | 80.7 % | 84.0 % | 100.0 % |
| Wrong and settled | 5 | 17 | 13 | 0 |
| Bizonytalan | 20 | 11 | 18 | 35 |
| Merchant not in dictionary (fair group): coverage / accuracy | 74.4 % / 100 % | 87.2 % / 73.5 % | 69.2 % / 92.6 % | 64.1 % / 100 % |
| Latency per call: median / worst | 0.98 s / 2.56 s | 0.10 s / 14.33 s | 0.27 s / 0.50 s | 0.17 s / 0.21 s |
| Latency per record (5 calls): median | 5.11 s | 0.56 s | 1.48 s | 0.88 s |
| Cost of the run | USD 0.034 | USD 0 API cost | USD 0 API cost | USD 0 API cost |

Dictionary alone on test: 63.6 % coverage, 100 % accuracy; rule-based baseline 13.1 %.

**Reading (for the author to check before it is quoted):**

- **Accuracy:** no local model matches the cloud model. The two Gemma models settle more records but wrongly: their errors are mostly mixed-assortment supermarkets settled into one category, usually groceries (8 for `gemma4:e2b`, 11 for `gemma3:4b`), and cryptic payment codes settled as `other` (7 for `gemma4:e2b`), which the cloud model left *Bizonytalan*. Neither reached the 5 % target on dev, so the rule took the highest threshold, and on dev a five-sample agreement still did not stop the errors.
- **`ministral-3:3b`** makes no wrong settled answer but adds only two dev records over the dictionary (coverage 60.4 % against 58.4 %): it abstains on every mixed merchant and cryptic code and settles 81 % of the unfamiliar merchants, all correctly. Its default temperature is 0.15, so its five samples hardly vary and the share says little about confidence; the safety comes from the model answering `unknown`, not from the vote.
- **Latency:** with the model loaded on the RTX 3050, a local call is 4–10 times faster than the cloud call (medians); one `gemma4:e2b` call took 14.3 s. The first load of a model takes 16–41 s and is not in the numbers (warm-up call).
- **Cost:** zero API cost locally. Energy, as an assumption: the three runs took 60–112 s of compute; at about 120 W for the whole laptop under load that is at most about 4 Wh per run, a fraction of a forint at a household electricity price. The laptop itself is not amortised, since it already exists. The cloud run cost USD 0.034, about USD 0.017 per 100 records of this mix.
- **Privacy:** the local run keeps all text on the machine; this is the main argument for a local model, and `ministral-3:3b` shows that a small local model can be safe (no wrong settled answer) at the price of coverage.
- **The supervisor's mixed-supermarket point holds:** the cloud model's five errors and most of the Gemma models' errors are the same kind of record, where card text carries no basket information; a model that settles more of them is not better.
