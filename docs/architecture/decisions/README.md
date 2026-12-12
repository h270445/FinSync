# Architecture Decision Records

Each significant, hard-to-reverse decision gets one short record: the context, the decision, and its consequences. Records are numbered and never rewritten after acceptance; a changed decision gets a new record that supersedes the old one.

## Index

| # | Title | Status |
| --- | --- | --- |
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-python-stdlib-and-sqlite.md) | Python standard library and SQLite for the prototype | Superseded by 0006 for the HTTP layer (2026-11-07) |
| [0003](0003-layered-package-layout.md) | Layered package layout | Accepted |
| [0004](0004-event-based-transaction-matching.md) | Event-based, rule-scored transaction matching | Accepted |
| [0005](0005-web-client-first.md) | Web app as the main user interface, built before the Android app | Accepted |
| [0006](0006-framework-based-stack.md) | Framework-based stack: FastAPI, PostgreSQL, React | Accepted, in steps (HTTP layer done 2026-11-07, storage on SQLAlchemy, Alembic and PostgreSQL done 2026-11-12) |
| [0007](0007-how-external-clients-reach-the-api.md) | How the Google Sheets script and the Android app reach the API | Accepted |
| [0008](0008-notification-time-and-calendar-day.md) | Notification time and the calendar day | Accepted |
| [0009](0009-api-tokens.md) | API tokens: one member, one group, stored as a hash | Accepted |
| [0010](0010-web-sign-in.md) | Web sign-in: e-mail or member id, scrypt password hash, HttpOnly session cookie | Accepted |
| [0011](0011-llm-categorization-layer.md) | LLM categorization layer: one provider behind an interface, confidence from five samples | Accepted |
| [0012](0012-no-multi-factor-authentication.md) | No multi-factor authentication in the thesis scope; step-up re-authentication as the next step | Accepted |
| [0013](0013-llm-in-the-live-flow.md) | LLM in the live flow: off by default, members first, a monthly budget, only the record text leaves | Accepted |
| [0014](0014-failed-sign-in-limits.md) | Failed sign-in limits: per login and address, no lockout from one address | Accepted |
| [0015](0015-mask-names-before-the-llm-call.md) | Mask people's names in the record text before the LLM call | Accepted |
| [0016](0016-live-demo-hosting.md) | Live demo: one container on a free hosting tier, reset at every start and every night | Proposed |

## Template

Copy this into `NNNN-short-title.md`:

```markdown
# NNNN. Title

- Status: Proposed | Accepted | Superseded by NNNN
- Date: YYYY-MM-DD

## Context
What forces the decision; what was known at the time.

## Decision
What we do.

## Consequences
What becomes easier, what becomes harder, what follow-up work it creates.
```
