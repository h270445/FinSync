# 0016. Live demo: one container on a free hosting tier, reset at every start and every night

- Status: Proposed (2026-12-12; the hosting option chosen by the author on 2026-12-12, the rest waits for the author)
- Date: 2026-12-12

## Context

The supervisor asked for a live demo that runs in the browser on the synthetic data, Dec 14–18, with clear demo sign-in details and a starting state that is easy to restore ([supervisor, 2026-12-09](../../planning/supervisor-feedback.md#2026-12-09--reply-to-the-m2-closing-note)); the link goes into the report around Dec 18. Until now FinSync ran only on the author's computer ([ADR 0007](0007-how-external-clients-reach-the-api.md) chose a tunnel over hosting and said hosting would be revisited "if a reviewer needs a permanently running instance"). The [demo seed](../../guides/demo.md) existed, but the web app was served only by the Vite development server, and the seed refused an existing database.

Requirements:

- **Synthetic data only.** No real person's data may reach the demo, so the hosting needs no data-processing agreement and its location does not enter the privacy notice of the [family pilot](../../planning/family-pilot-readiness.md).
- **Easy reset.** Visitors share one group; a visitor's changes must not stay for the next one longer than a day, and the author must be able to reset it in one action.
- **The seed's day.** The demo's bank export is dated the day of the seed, and the phone purchase links to the export row only on the same day, so the seed has to be renewed daily.
- **Little cost and operating work** before the feature freeze (Dec 18).
- **The security of PR #49 must hold behind a proxy:** the failed sign-in limit counts per client address ([ADR 0014](0014-failed-sign-in-limits.md)).

Options considered (prices checked on 2026-12-12):

| Option | For | Against |
| --- | --- | --- |
| **A. Render free web service (Frankfurt), Docker** | No cost; HTTPS and a stable `onrender.com` address included; deploys from the repository; no disk, so every restart is a clean seed by itself | Sleeps after 15 minutes without traffic, the first request then waits about a minute; 750 free hours a month per workspace; a US company (EU data centre) |
| B. Small VPS (Hetzner CX23, about 5.49 € a month plus IPv4) with Caddy | Always on; rehearses the family pilot's hosting (blocker B1) | Server to patch and watch; a cron job and Caddy to set up; must stay separate from the pilot's database anyway |
| C. HUN-REN Cloud VM through the supervisor's project | Academic, no fee mentioned | Needs a project request in the supervisor's name and about a week; uncertain before Dec 18 |
| D. Tunnel from the author's computer (ADR 0007) | Nothing new | Works only while the computer is on; not a link for a report |

## Decision

Option A, chosen by the author on 2026-12-12 from the options offered. The demo is one container built by [`deploy/demo/Dockerfile`](../../../deploy/demo/Dockerfile) and described by the Render Blueprint [`render.yaml`](../../../render.yaml):

1. **One origin.** The image builds the web app and the API serves it (`python -m finsync.api --web-dir`): a file of the build when one matches the path, otherwise `index.html`; `/v1` keeps its JSON answers. No CORS rules and no second server, as in development (the Vite proxy).
2. **Reset by seeding.** [`deploy/demo/start.sh`](../../../deploy/demo/start.sh) seeds the demo (`python -m finsync.api.demo --live`) into a SQLite file in `/tmp`, serves it until 03:00 Budapest time, then seeds again. A restart in the Render dashboard, a redeploy and Render's sleep after 15 idle minutes reset it too. `--live` deletes an existing file only when it holds the demo group and nothing else.
3. **Browser-only walk-through.** `--live` sends the demo phone notification at seed time, because a visitor has no phone; importing the day's bank export (served at `/demo-bank-export.csv`) then shows the automatic link. The phone token is printed only to the server log.
4. **Public, made-up sign-in.** The web app built with `VITE_FINSYNC_DEMO=1` shows the demo sign-in details on W1 with buttons that fill them in, and links the export on W7. A normal build shows neither.
5. **The model is off.** No `FINSYNC_ANTHROPIC_API_KEY` is set, so nothing leaves the server ([ADR 0013](0013-llm-in-the-live-flow.md)); W8 says the server has no model. Turning it on would need a separate key with a spending limit set in the provider's console, on top of the group's monthly budget.
6. **Client address.** `FORWARDED_ALLOW_IPS="*"` lets Uvicorn take the client address from `X-Forwarded-For`, where Render puts the visitor's address first, so the sign-in limit counts per visitor and one visitor's typos cannot lock out everyone. Only Render's proxy can reach the container.
7. **Not indexed.** `--noindex` adds `X-Robots-Tag: noindex, nofollow` to every answer, and `robots.txt` disallows everything.
8. The image runs as a user without rights outside `/app/web` and `/tmp`.

## Consequences

- **Deployed on 2026-12-12** at <https://finsync-nv5v.onrender.com>, a web service created by hand with the settings of `render.yaml` ([live-demo guide](../../guides/live-demo.md)). Render checks a new deploy with `HEAD /`; the web app route answered only `GET`, and the address kept answering from the previous instance until it answered `HEAD` too (PR #55).

- The supervisor and the committee can try FinSync from a link, without installing anything; the first page load after a quiet period takes about a minute (said next to the link in the report).
- Visitors who are there at the same time see each other's changes until the next reset; the sign-in page says so.
- SQLite in the demo, PostgreSQL in the test suite and later in the pilot: both engines stay supported ([ADR 0006](0006-framework-based-stack.md)); the demo does not exercise PostgreSQL.
- A client that sends its own `X-Forwarded-For` can still choose the address Render puts after the real one, not the first one; if Render ever changed the order, the per-address limits would weaken to the per-login limit (30 in 15 minutes) of ADR 0014. Acceptable for synthetic data.
- The free tier can change or end; the same image runs on any container host (option B with Caddy in front) without change.
- ADR 0007 stays for the Android app during development; this ADR covers only the browser demo.
