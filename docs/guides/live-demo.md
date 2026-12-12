# Live demo: build, run and deploy

**Live at <https://finsync-nv5v.onrender.com>** (deployed 2026-12-12). The public demo of FinSync in the browser, on the synthetic data of the [M2 demo](demo.md) ([ADR 0016](../architecture/decisions/0016-live-demo-hosting.md)). One container holds the web app and the API; it seeds the demo at every start and again every night at 03:00 Budapest time.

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
   Or create the web service by hand (as on 2026-12-12): runtime **Docker**, region **Frankfurt**, instance **Free**, branch `main`, Dockerfile path `./deploy/demo/Dockerfile`, build context `.`, health check path `/robots.txt`, environment variable `FORWARDED_ALLOW_IPS` = `*`. The repository's root `Dockerfile` is the plain API image without the web app and the seed: a service built from it answers `404` on `/` and `500` on sign-in.
3. The first build takes a few minutes. Render gives the address (the demo's is <https://finsync-nv5v.onrender.com>); it goes into the report.
4. Open it, sign in with the demo button and walk through [demo.md](demo.md) from step 1b.

Nothing secret is needed: the demo has no model key and no database password. Render redeploys when `finsync/`, `web/`, `deploy/demo/` or `requirements.txt` change on `main`.

## Reset

| When | How |
| --- | --- |
| Every night | At 03:00 Budapest time the server stops and the demo is seeded again (`FINSYNC_DEMO_RESET_AT` changes the time). |
| After 15 minutes without visitors | Render puts the free service to sleep; the next visit starts it with a fresh seed (about a minute). |
| At once, before a presentation | Render dashboard → the demo service → **Manual Deploy → Restart service** (or **Deploy latest commit**). |

## What differs from the local demo

- **Step 1a is already done.** The demo phone's notification (PELDABOLT KFT, 4 990 Ft) is sent at seed time, because a browser visitor has no phone. Download the day's export from the sign-in page or W7 (`/demo-bank-export.csv`) and import it: the result shows **"Automatikusan összekapcsolva: 1"**.
- **The model is off.** Step 4.4 is skipped; W8 says that the server has no model.
- **Shared state.** Everyone signed in at the same time works on the same group until the next reset.
- **The emulator (optional).** The phone token is in the Render log (**Logs**, line "API token of the demo phone"); the app's server address is the Render URL. A second notification would be a second PELDABOLT event, so do this only on a fresh seed instead of the import.

## Checks

- `GET /robots.txt` answers `Disallow: /` and every answer carries `X-Robots-Tag: noindex, nofollow`.
- Five wrong passwords for one login from one browser give `429` for that browser only ([ADR 0014](../architecture/decisions/0014-failed-sign-in-limits.md)); Render's address header is trusted through `FORWARDED_ALLOW_IPS`.
- Checked live on 2026-12-12 at https://finsync-nv5v.onrender.com: sign-in with the demo button, W2 at the seed's total plus the phone purchase (36 080 Ft), the day's export downloaded and previewed (3 rows, 0 errors), `robots.txt` and the noindex header, `429` after five wrong passwords, `HEAD /` 200.
- Checked on 2026-12-12 with the image locally: seed, sign-in with the demo button, export downloaded from W7 and imported (1 linked, 2 new), reset loop (stop and reseed at the set time), `429` per forwarded address.
