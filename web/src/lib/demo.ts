/**
 * The public live demo (ADR 0016): the demo image builds the web app with VITE_FINSYNC_DEMO=1, so the sign-in
 * page shows the demo's made-up sign-in details and W7 links the demo bank export. A normal build shows neither.
 */
export const isDemo = (): boolean => import.meta.env.VITE_FINSYNC_DEMO === '1'

/** Written by `python -m finsync.api.demo --live` next to the web app, dated the day of the last reset. */
export const DEMO_EXPORT_URL = '/demo-bank-export.csv'
export const DEMO_PASSWORD = 'finsync-demo-2026'
export const DEMO_GUIDE_URL = 'https://github.com/h270445/FinSync/blob/main/docs/guides/demo.md'
