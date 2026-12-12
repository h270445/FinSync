# Live demo: build, run and deploy

The public demo of FinSync in the browser, on the synthetic data of the [M2 demo](demo.md) ([ADR 0016](../architecture/decisions/0016-live-demo-hosting.md)). One container holds the web app and the API; it seeds the demo at every start and again every night at 03:00 Budapest time.

Sign-in details (made up, public on purpose): `anna` (admin) or `balint` (member), password `finsync-demo-2026`. The sign-in page shows them with buttons that fill them in.

## Try the image locally

From the repository root, with Docker:

```bash
docker build -f deploy/demo/Dockerfile -t finsync-demo .
docker run --rm -p 8080:8080 finsync-demo
```

Open <http://localhost:8080>. The log shows the seed, the phone token (for the emulator, see below) and the time of the next reset. Stop with Ctrl+C; the next start is a fresh seed.

Without Docker, the same in two commands (virtual environment active, web app built with the demo notice):

```bash
cd web && VITE_FINSYNC_DEMO=1 npm run build && cd ..
python -m finsync.api.demo --db /tmp/finsync-demo.db --export-dir web/dist --live
python -m finsync.api --db /tmp/finsync-demo.db --web-dir web/dist --noindex
```

## Deploy on Render (author, once)

1. Sign in at <https://render.com> with GitHub (the free plan needs no card) and allow Render to read the FinSync repository.
2. **New → Blueprint**, choose the repository. Render reads [`render.yaml`](../../render.yaml): one free web service, `finsync-demo`, Frankfurt, Docker, branch `main`. Apply.
3. The first build takes a few minutes. The address is `https://finsync-demo.onrender.com` (or with a suffix if the name is taken); it goes into the report.
4. Open it, sign in with the demo button and walk through [demo.md](demo.md) from step 1b.

Nothing secret is needed: the demo has no model key and no database password. Render redeploys when `finsync/`, `web/`, `deploy/demo/` or `requirements.txt` change on `main`.

## Reset

| When | How |
| --- | --- |
| Every night | At 03:00 Budapest time the server stops and the demo is seeded again (`FINSYNC_DEMO_RESET_AT` changes the time). |
| After 15 minutes without visitors | Render puts the free service to sleep; the next visit starts it with a fresh seed (about a minute). |
| At once, before a presentation | Render dashboard → `finsync-demo` → **Manual Deploy → Restart service** (or **Deploy latest commit**). |

## What differs from the local demo

- **Step 1a is already done.** The demo phone's notification (PELDABOLT KFT, 4 990 Ft) is sent at seed time, because a browser visitor has no phone. Download the day's export from the sign-in page or W7 (`/demo-bank-export.csv`) and import it: the result shows **"Automatikusan összekapcsolva: 1"**.
- **The model is off.** Step 4.4 is skipped; W8 says that the server has no model.
- **Shared state.** Everyone signed in at the same time works on the same group until the next reset.
- **The emulator (optional).** The phone token is in the Render log (**Logs**, line "API token of the demo phone"); the app's server address is the Render URL. A second notification would be a second PELDABOLT event, so do this only on a fresh seed instead of the import.

## Checks

- `GET /robots.txt` answers `Disallow: /` and every answer carries `X-Robots-Tag: noindex, nofollow`.
- Five wrong passwords for one login from one browser give `429` for that browser only ([ADR 0014](../architecture/decisions/0014-failed-sign-in-limits.md)); Render's address header is trusted through `FORWARDED_ALLOW_IPS`.
- Checked on 2026-12-12 with the image locally: seed, sign-in with the demo button, export downloaded from W7 and imported (1 linked, 2 new), reset loop (stop and reseed at the set time), `429` per forwarded address.
