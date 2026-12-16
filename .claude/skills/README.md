# Agent skills

Versioned instructions for the coding agent (Claude Code), one folder per skill with a `SKILL.md`. Claude Code loads a skill when its description fits the task, or when it is named (`/session-wrap-up`). They turn recurring, discipline-heavy FinSync workflows into fixed procedures with a clear input, output, prohibitions, self-checks and human checkpoints (supervisor's request, 2026-10-29 and 2026-11-11, action D1).

| Skill | Version | Use when | Helper |
| --- | --- | --- | --- |
| [endpoint-and-screen-checklist](endpoint-and-screen-checklist/SKILL.md) | 1.2 | Adding or changing an API route or a web screen | – |
| [session-wrap-up](session-wrap-up/SKILL.md) | 1.3 | Closing a working session: time log, plan, AI usage, one pull request, branch cleanup through Remote Control | `check_time_log.py` |
| [dev-test-evaluation](dev-test-evaluation/SKILL.md) | 1.1 | Any measurement: tuning, comparing methods, LLM runs | – |
| [bank-notification-privacy](bank-notification-privacy/SKILL.md) | 1.0 | Real bank notification formats, parser patterns and fixtures | `mask_captures.py` |
| [supervisor-status-email](supervisor-status-email/SKILL.md) | 1.1 | Drafting a status e-mail to the supervisor | [example-sent-email.md](supervisor-status-email/example-sent-email.md) |
| [docs-and-comments](docs-and-comments/SKILL.md) | 1.1 | Writing code or docs, and before the pull request: why-comments, module docstrings, which doc changes with what, the thesis map | `check_docs.py` |
| [android-emulator-e2e](android-emulator-e2e/SKILL.md) | 1.4 | After an Android app or ingest change: build and test on an emulator, on the author's computer, then check the forwarded events and the sign-in limit in the web app; also the M2 demo on the emulator and the real-phone variant | – |
| [milestone-package](milestone-package/SKILL.md) | 1.0 | Putting a milestone package together (M2, M3, M4): gates on the submitted commit, criteria with evidence, release notes, fix log, the tag prepared for the author | `check_release.py` |
| [supervisor-feedback-intake](supervisor-feedback-intake/SKILL.md) | 1.0 | The supervisor's reply arrives: English summary with actions, every point carried into the plan, milestone, ADRs, designs and thesis map | – |
| [thesis-manuscript](thesis-manuscript/SKILL.md) | 1.0 | The Hungarian thesis in Word: drafts from the repository's evidence for the author to rewrite, SZTE format, no number or source without evidence | `check_manuscript.py`, [terminology.md](thesis-manuscript/terminology.md) |

## Rules

- A skill changes only through a pull request. Every change bumps its version (1.0 → 1.1 for a clarification or a new check, 2.0 when the procedure changes) and adds a row to its change log.
- Each use that taught something (time saved, a miss, a false alarm) is logged in [docs/ai-usage.md](../../docs/ai-usage.md#skill-usage), the evidence for the methods chapter.
- Skills never weaken the project's rules: synthetic data only, group isolation, the frozen matching engine, one pull request per session.
- Helper scripts use the Python standard library only and run from the repository root.
