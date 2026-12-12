# UI design exports and screenshots

Two kinds of images: screenshots of the built app on the synthetic demo data (`screenshots/`), for the visual GUI/UX check the supervisor asked for before the `v0.3.0` tag ([feedback, 2026-12-01](../../planning/supervisor-feedback.md#2026-12-01--reply-to-the-m2-closing-package)), and approved Figma designs, if any are exported later.

- Figma file: *link to be added*
- Screen list and purpose: [user-interface.md](../user-interface.md#screens)

## Rules for Figma exports

- Commit only **approved** frames, as PNG (2x at most, ideally under 500 KB each). SVG only for icons or diagrams.
- File name: `<screen-id>-<short-name>-v<version>.png`, for example `w5-review-queue-v1.png`. A changed design gets a new version; old versions stay so the thesis can show iterations.
- Work-in-progress and bulk exports go to `exports/` in this folder. It is **not yet ignored by git** (the rule `docs/design/ui/exports/` in `.gitignore` is pending), so do not stage it.
- Never commit `.fig` files. Figma Make code goes into `web/` only after it is rewritten and reviewed ([user-interface.md](../user-interface.md#technology-proposed)).
- Only synthetic data on screens; no real names, account numbers or amounts.

## Screenshots of the built app (2026-12-01)

Files in [screenshots/](screenshots/README.md). Taken on `main` after `v0.3.0`'s last feature commit, on the [demo seed](../../guides/demo.md) (group `demo-csalad`, members `anna` and `balint`, made-up shops and amounts), signed in as `anna` (admin), after demo step 1a (the PELDABOLT KFT phone notification) and, for every screen after W7, step 1b (the bank export imported). Desktop: 1440 × 900 viewport at 1×; mobile: 390 × 844 at 2× (the layout below 768 px). Full-page captures, reduced to 256 colours. The web screens were retaken on 2026-12-09 after the supervisor's UX points (mobile bottom navigation with a "Több" menu, member and group chip in the header, collapsible W8 sections, W2 rows linking to the filtered W3 list); the demo seed then put every purchase in December, so the two previous-month images are still the 2026-12-01 ones, with the old navigation.

| Screen | Desktop | Mobile | What it shows |
| --- | --- | --- | --- |
| W1 Sign in | [desktop](screenshots/w1-sign-in-desktop.png) | [mobile](screenshots/w1-sign-in-mobile.png) | E-mail address or member id and password |
| W2 Overview, current month | [desktop](screenshots/w2-overview-desktop.png) | [mobile](screenshots/w2-overview-mobile.png) | December: one item waiting for review flagged in the totals, the transfer left out, four suggested-only categories; every category and member row links to the filtered event list |
| W2 Overview, previous month | [desktop](screenshots/w2-overview-previous-month-desktop.png) | [mobile](screenshots/w2-overview-previous-month-mobile.png) | November (2026-12-01, old navigation): one item waiting for review flagged in the totals, the transfer left out, three suggested-only categories |
| W3 Events | [desktop](screenshots/w3-events-desktop.png) | [mobile](screenshots/w3-events-mobile.png) | Table on desktop, cards on mobile; PELDABOLT with two sources, two MINTA KAVEZO events kept apart, suggestion markers |
| W4 Event detail | [desktop](screenshots/w4-event-detail-desktop.png) | [mobile](screenshots/w4-event-detail-mobile.png) | PELDABOLT KFT: category card, the notification and the file record, the automatic link in the decision history |
| W5 Review queue | [desktop](screenshots/w5-review-queue-desktop.png) | [mobile](screenshots/w5-review-queue-mobile.png) | The bakery purchase: score breakdown 1.00 / 1.00 / 0.50, total 0.85 |
| W6 Add transaction | [desktop](screenshots/w6-add-transaction-desktop.png) | [mobile](screenshots/w6-add-transaction-mobile.png) | The empty manual-entry form |
| W7 File import, preview | [desktop](screenshots/w7-import-preview-desktop.png) | [mobile](screenshots/w7-import-preview-mobile.png) | `demo-bank-export.csv` mapped and checked, nothing stored yet |
| W7 File import, result | [desktop](screenshots/w7-import-result-desktop.png) | – | 3 rows imported: 1 linked automatically, 2 new events |
| W8 Settings | [desktop](screenshots/w8-settings-desktop.png) | [mobile](screenshots/w8-settings-mobile.png) | Desktop: members and roles, the demo phone's token (prefix only), rules, own accounts, the LLM setting (off, monthly budget), each a collapsible section; mobile: the five sections closed |
| A1/A2 Android app, main screen | – | [phone](screenshots/a1-a2-android-main-top.png) | The one screen of today's app (A1 setup and A2 status together, [view 2](../../architecture/design-views.md#2-page-flow-w1w8-and-android-a1a2)): notification access, server and masked token, Save / Send now, "Waiting: 0, sent: 1, refused by server: 0", "Last: … sent (201)", watched bank apps, the first captured record |
| A1/A2 Android app, capture log | – | [phone](screenshots/a1-a2-android-main-log.png) | The same screen with the log box scrolled: the simulated record's extras, `transaction_candidate`, `listener_connected` |
| Android notification shade | – | [phone](screenshots/android-notification-shade.png) | The simulated OTP Bank notification of demo step 1a (posted with adb, so it shows as from "Shell") |

The Android images come from the emulator (AVD `FinSync_API36`, API level 36, 1080 × 2400) in the demo mode of the [android-emulator-e2e skill](../../../.claude/skills/android-emulator-e2e/SKILL.md): demo seed, case A posted as a simulated notification and forwarded (`201`), the PELDABOLT KFT event created. No real phone and no real notification; the token is masked by the app.

The file picker's "Choose File" label is the headless browser's own text, not the app's.

### Taking the screenshots again

1. Seed a fresh demo database and start the API on it ([demo guide](../../guides/demo.md), step 0), then do step 1a (the `curl` variant is enough) and start `npm run dev` in `web/`.
2. In `web/`: `node scripts/capture-screenshots.mjs <path of demo-bank-export.csv> <output folder> pre`, then the same without `pre` ([script](../../../web/scripts/capture-screenshots.mjs); it needs Playwright with Chromium).
3. Reduce the PNGs to 256 colours (for example Pillow's `quantize(256)`) before committing; each file stays under 200 KB.

## Index

| Screen | File | Version | Status |
| --- | --- | --- | --- |
| – | – | – | No Figma exports yet; the built app's screenshots are above |
