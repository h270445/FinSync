# M3 — Preliminary final package

- Deadline: 2027-01-15 23:59
- Tag: `v0.9.0`
- Status: planned
- Internal target: 2027-01-08
- Feature freeze: none (the planned 2026-12-18 freeze was lifted by the supervisor on 2026-12-17: the software and the manuscript go on in parallel; the tag is a snapshot of `main`)

## Expected result (course)

Runnable system, test and measurement results, a short professional report, known limitations, and the planned continuation for Szakdolgozat II.

## Acceptance criteria

- [ ] A person new to the project can install, run, test and evaluate the system using only [getting-started.md](../../guides/getting-started.md) (tried on a clean machine).
- [ ] All tests pass on the tagged commit.
- [ ] Final matching, categorization and security results with the commit id and command are in `docs/evaluation/results/`.
- [ ] Documentation describes the actual implementation (every design marked Accepted or updated to match).
- [ ] Known limitations are listed.
- [ ] The Szakdolgozat II. plan (refinement and thesis writing) is written.
- [ ] [AI usage](../../ai-usage.md) is complete: significant uses and how their output was checked.

## Checklist

- [ ] Full matching dataset, thresholds tuned on the development split, results on the test split.
- [ ] LLM vs rule categorization measured on the same dataset (accuracy, error patterns, latency, cost).
- [ ] Security and privacy evaluation results.
- [ ] Edge-case tests (late manual entries, rounded amounts, time zones).
- [ ] Clean-machine setup test.
- [x] Python test suite re-run on PostgreSQL after the December security changes, so both supported engines have fresh evidence (supervisor, 2026-12-09). (Done 2026-12-12 on `main` at `723aa8c`, the merge of #55, with #49's security changes, in a fresh virtual environment from `requirements.txt`, Python 3.13: SQLite `Ran 307 tests, OK`; PostgreSQL 16.15 `Ran 307 tests, OK (skipped=12)`. The first PostgreSQL run had 2 failures, both in the live demo's `--live` reseed, which deletes the SQLite demo file and so cannot run where the test runner maps file paths to PostgreSQL schemas; the live demo runs on SQLite by design ([ADR 0016](../../architecture/decisions/0016-live-demo-hosting.md)), so these two tests are now skipped on PostgreSQL like the other SQLite-only tests. No storage code changed.)
- [ ] Live browser demo on the synthetic data, with clear demo sign-in details and an easily restored starting state; link in the Dec 18 report (supervisor, 2026-12-09). (2026-12-12: demo image, nightly and per-start reset and the W1 sign-in notice built, [ADR 0016](../../architecture/decisions/0016-live-demo-hosting.md), [live-demo guide](../../guides/live-demo.md); deployed and checked live on 2026-12-12 at <https://finsync-nv5v.onrender.com>; the link goes into the Dec 18 report.) (2026-12-16: PR #56 with the address and checks merged; the link is in the Dec 18 report draft, not yet sent.)
- [x] Local OpenAI-compatible model on the same 200-item categorization runner: privacy, accuracy, cost and latency next to the cloud model (supervisor, 2026-12-01 and 2026-12-09). (Done 2026-12-12 on the author's laptop: `gemma4:e2b`, `gemma3:4b`, `ministral-3:3b`, [comparison](../../evaluation/local-model-runbook.md#10-the-comparison-run-on-2026-12-12).)
- [ ] Known mixed-assortment chains steer to category lines, with the web split suggestion highlighted, and the drop in wrong settlements measured on the same 200-item set against the hybrid baseline (supervisor, 2026-12-17, the primary next step; Jan 4–8 by the author's decision of 2026-12-17).
- [ ] Manuscript chapters 1–3 rewritten in the author's own voice for M3; chapters 4–9 embed the process, state, screen-flow and security figures as they are expanded (supervisor, 2026-12-17).
- [ ] Short professional report (`docs/report.md` or PDF linked from `docs/README.md`).
- [ ] Release notes, tag `v0.9.0`, e-mail.
