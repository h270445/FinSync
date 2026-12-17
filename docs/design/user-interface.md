# User interface

- Status: **Built for M2**: all eight web screens W1–W8 are in [`web/`](../../web/README.md) (W3–W5 2026-11-08, W1 and W7 2026-11-12, W6 2026-11-14, W2 and W8 2026-11-19, category correction 2026-11-24); screenshots on the demo data in [ui/](ui/README.md) (2026-12-01)
- Date: 2026-10-09
- Decision record: [ADR 0005](../architecture/decisions/0005-web-client-first.md)
- Figma prompts: [figma-prompts.md](figma-prompts.md)
- Exported screens: [ui/](ui/README.md)

## Summary

FinSync has three clients with different jobs. Only one of them is a full user interface:

| Client | Job | Amount of UI |
| --- | --- | --- |
| **Web app** (desktop browser first, usable on a phone) | Everything a member looks at or decides: events, match review, corrections, manual entry, file import, tokens | Full UI, built first |
| **Android app** | Reads supported banking notifications in the background and sends them to the ingest endpoint | Two screens: setup and status |
| **Google Sheets script** (dropped 2026-12-01) | Would have sent new sheet rows to the bulk endpoint; dropped on the supervisor's advice, spreadsheet data comes in through W7 | – |

The web app is built first because the review and correction flow (roadmap item 2) needs a screen, it is the easiest client to test and demonstrate, and reviewers can open it without installing anything. Android is not a UI problem: its risk is notification access on a real device, which the October spike covers.

## Technology (proposed)

React with TypeScript (Vite), Tailwind CSS and shadcn/ui components in `web/`, calling the same `/v1` JSON API as the other clients; the Android app uses Kotlin and Jetpack Compose. Details and reasons: [technology stack](../architecture/technology-stack.md).

Consequence for design work: Figma Make also generates React with Tailwind, so its code can be a **starting point** for a component. It is never committed as generated: it is rewritten to use the project's components, the typed API client and TanStack Query, and reviewed like any other code.

## Screens

UI text is Hungarian, amounts in HUF (`12 990 Ft`), dates `2026. 10. 09.`. All example data is synthetic.

### Web app

| # | Screen | Purpose | API (current or planned) | Needed by |
| --- | --- | --- | --- | --- |
| W1 | Sign in | E-mail address or member id and password (session cookie); the group is asked only if the member belongs to several | `POST`, `GET` and `DELETE /v1/session` ([ADR 0010](../architecture/decisions/0010-web-sign-in.md)) | M2 |
| W2 | Overview | Month totals per category and per member (built 2026-11-19), counted on deduplicated events, without transfers within the group; events waiting for review are flagged in the totals and counted; month picker; every currency summed on its own, HUF first. Split events count by their category lines, and a line says how much of the category split is only a suggestion or marked mixed (2026-11-24) | `GET /v1/overview` | M2; drill-down built 2026-12-09 (supervisor): a category or member row opens W3 filtered to it and the month (`/esemenyek?honap=2026-12&kategoria=groceries`, `&tag=anna`); the month is in the address too, so Back returns to it |
| W3 | Events | Deduplicated list: date, merchant, amount, category, source badges (notification, sheet, manual, file), review flag; filter by month, member, category, source. Category correction (2026-11-24): a suggested category is lighter with a "javaslat" marker and its source on hover; one tap confirms it, the select changes it (on phones too, below the card); "only uncertain categories" filter. Since 2026-12-09 month, member and category are kept in the address (`honap`, `tag`, `kategoria`) and counted as W2 counts: the member of the primary record, an event split into lines under each line's category, transfers in no category | `GET /v1/events`, `PUT /v1/events/{id}/category` | M1 side track; correction M2 |
| W4 | Event detail | The records behind one event, raw payload, source reference, import batch, decision history; **Split** action; category card (2026-11-24): source and certainty in Hungarian (for the model, how many of five answers agreed), confirm or change with "always use this for …" only at a clear merchant, "mixed" checkbox, line editor pre-filled with the whole amount (the last line takes the remainder), transfer mark, "ask the model" for a suggestion with its scheduled time, category history | `GET /v1/events`, `GET /v1/events/{id}/decisions`, `POST /v1/events/{id}/split`, `PUT /v1/events/{id}/category`, `.../mixed`, `.../category-lines`, `.../transfer`, `GET .../category-changes`, `POST .../llm-suggestion` | M2 |
| W5 | Review queue | Two records side by side, score and feature breakdown (amount, time, merchant), **Same purchase** / **Different purchases** | `GET /v1/matches/review`, `POST /v1/matches/{id}/confirm`, `.../reject` | M2 |
| W6 | Add transaction | Manual entry form (built 2026-11-14): direction, amount, currency, date with an optional Budapest time (without a time the entry is a calendar day), merchant, description; the member is the signed-in one and the category is automatic; after saving, the match outcome with a link to the event or the review queue | `POST /v1/transactions` | M2 |
| W7 | Import file | Upload a spreadsheet export, preview rows, import, summary per outcome (new, linked, needs review, re-delivery, rejected rows with reasons) | `POST /v1/imports` (`dry_run` for the preview; implemented 2026-11-12, CSV and XLSX) | M2 |
| W8 | Settings | Member and group settings, see [Settings](#settings). Built 2026-11-19: member list with roles (an admin changes them), the member's own API tokens (create, shown once; revoke; last used), group merchant → category rules, own accounts and counterparties for transfers; members see group settings read-only. Added 2026-11-24: the LLM setting (when the model is asked: never by default, X hours after arrival, daily or weekly at a Budapest time; monthly budget and what was spent; a message when the budget is used up or the server has no model; an admin changes it, every member sees it) | `/v1/members`, `/v1/tokens`, `/v1/merchant-rules`, `/v1/own-accounts`, `/v1/llm-settings` | M2 |

### Settings

Two levels. A member changes their own settings; group settings are changed only by the group's owner. Since 2026-11-19 the owner is a role: every membership is `admin` or `member`, an admin changes the group settings, and the group always keeps at least one admin (author's decision, 2026-11-19: basic role-based permissions now). ⭐ marks what is planned for this semester (M2), the rest is later.

**Member:**

| Setting | Default | |
| --- | --- | --- |
| Category questions on or off | On | ⭐ |
| Daily question limit | None (no limit); optional maximum, questions over it go to the "uncertain categories" filter | ⭐ |
| Amount below which no question is asked | 2 000 Ft | ⭐ |
| Quiet hours for questions (for example 22:00–07:00; questions wait until morning) | Off | |
| API tokens for the Android app: create (shown once), revoke, last used | – | ⭐ |
| Language and date format | Hungarian | |

**Group:**

| Setting | Default | |
| --- | --- | --- |
| Members: list and admin/member roles (built 2026-11-19); invite, remove (from the command line until then) | – | ⭐ |
| Own accounts and counterparties: account numbers and names whose records are transfers within the group (built 2026-11-19) | – | ⭐ |
| Category list: rename, add, merge | Starting list from the [categorization design](categorization.md#open-questions) | ⭐ |
| Merchant memory: the learned "merchant → category" entries, edit or delete; mark a merchant as mixed-assortment. These group rules are the first, deterministic layer of the hybrid categorizer (supervisor, 2026-11-16) | Filled from corrections | ⭐ |
| LLM category suggestions: when the model is asked about uncertain categories (*never*, *X hours after arrival*, *daily* or *weekly* at a Budapest time) and the monthly budget in USD (built 2026-11-24; [design](categorization.md#when-the-llm-is-called-proposed-by-the-author-2026-11-19)) | Never; 24 h, 20:00, Sunday; USD 1.00 | ⭐ |
| Import mappings: bank export columns, sheet category values (for example "kaja" → groceries) | Asked on first use | |
| Currency and time zone | HUF, Europe/Budapest | |

**Deliberately not settings:** the matching thresholds (0.85 / 0.60) and the category question thresholds (0.80 / 0.20). They are part of the measured result: a member-chosen value would make the reported accuracy untrue for their data, and a bad value causes silent false merges. A later "careful / normal" switch that only sends more cases to review is possible.

**Later, not this semester:** CSV export, deleting the group's data, choosing the LLM provider.

**Layout (supervisor, 2026-12-09; built the same day):** the five blocks are collapsible sections (a native `<details>`), closed on a phone and open on a desktop; `/beallitasok#tokenek` (also `#tagok`, `#szabalyok`, `#szamlak`, `#nyelvi-modell`) opens one.

### Android app

| # | Screen | Purpose |
| --- | --- | --- |
| A1 | Setup | Server URL, API token, notification-access permission, supported bank apps |
| A2 | Status | Last notifications sent, waiting queue, errors, a test-send button |

Planned (supervisor, 2026-11-23 and 2026-12-09, a later step; on 2026-12-17 named the next GUI step, after the mixed-chain work): the everyday settings and status view kept apart from the developer diagnostic log, which today shares the main screen.

## Design principles

- **Traceability is visible.** Every event shows which sources it came from; nothing is merged silently.
- **Uncertainty is explicit.** Events waiting for review are marked in every list and counted on the overview.
- **Every correction is reversible** and shows who did it and when.
- **Plain, accessible layout:** one accent colour, readable tables, keyboard-usable, WCAG AA contrast, works from 360 px width.
- **Every screen reachable on a phone at first sight** (supervisor, 2026-12-09): at 390 px the top navigation strip is cut after "Ellenőrzés" with no scroll hint, hiding "Új tétel", "Importálás" and "Beállítások", and the signed-in member and group disappear from the header. Built 2026-12-09: below 768 px a bottom bar with the four everyday screens (Áttekintés, Események, Ellenőrzés with the waiting count, Új tétel) and "Több" for Importálás and Beállítások, marked active when one of them is open; the member and group stay in the header as a chip. The desktop keeps the side navigation.
- **A mixed item points to its split** (supervisor, 2026-12-17, planned): an event at a known mixed-assortment store shows the split suggestion prominently on the list and the detail, instead of a settled single category ([categorization](categorization.md#mixed-baskets)).
- **Data minimization:** the UI shows only the group's own data; raw payloads are behind an explicit "show raw" toggle.

## Design workflow

1. **Wireframes** (low fidelity, greyscale) for W3, W5 and A1 first: they carry the main risk and the demo.
2. **One styled key screen** (W5 review queue) to fix the visual language: colours, type, spacing, badges.
3. Remaining screens in the same style.
4. Review each screen against this document and the API; record the outcome in the [AI-usage log](../ai-usage.md).
5. Export approved frames to [ui/](ui/README.md) and link them from here.

Figma is the design tool (prompt-based generation with Figma Make or First Draft, then manual editing). Low-fidelity wireframes are enough for most screens; the thesis is judged on the working prototype, not on pixel-perfect mockups.

## Storing design output

| Output | Where | In git? |
| --- | --- | --- |
| Figma file (source of truth) | Figma cloud; link in [ui/README.md](ui/README.md) | Link only |
| Approved screen exports (PNG, 1x or 2x) | `docs/design/ui/` | Yes, small and referenced from docs and the thesis |
| Raw or work-in-progress exports | `docs/design/ui/exports/` (local only) | No; ignore rule pending |
| `.fig` backups | Outside the repository | No |
| Figma Make generated code | Copied into `web/` only after rewriting and review | Only the reviewed version |

Figma keeps the design in its cloud, so there is usually nothing local to ignore; teams commit only the curated images their docs reference and ignore bulk export folders. The `exports/` ignore rule is pending ([ui/README.md](ui/README.md)).

## Open questions

- Is Hungarian-only UI enough, or does the thesis demo need English labels too?
