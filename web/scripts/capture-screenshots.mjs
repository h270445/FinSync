// Takes the W1–W8 screenshots of docs/design/ui/screenshots/ on the synthetic demo data.
//
// Needs Playwright with Chromium (not a dependency of the web app: `npm i -g playwright` and
// `npx playwright install chromium`, or a machine that already has them), the demo database with
// demo step 1a done, the API on port 8080 and `npm run dev` on port 5173. The full recipe, in order,
// is in docs/design/ui/README.md ("Taking the screenshots again").
//
//   node scripts/capture-screenshots.mjs <demo-bank-export.csv> <output folder> pre   # mobile W1, W7 preview
//   node scripts/capture-screenshots.mjs <demo-bank-export.csv> <output folder>       # the rest
//
// The two runs exist because W7 imports the export file once (desktop): a mobile preview taken after
// that would show "Ezt a fájlt már importáltad". Sign-in: anna / finsync-demo-2026 (demo seed).
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const { chromium } = require('playwright')

const [csv, out, phase] = process.argv.slice(2)
if (!csv || !out) {
  console.error('usage: node scripts/capture-screenshots.mjs <demo-bank-export.csv> <output folder> [pre]')
  process.exit(2)
}
const BASE = process.env.FINSYNC_WEB ?? 'http://localhost:5173'
const DESKTOP = { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }
const MOBILE = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
// The PELDABOLT KFT event of demo step 1a, which the import links to (id 8 on a fresh seed).
const DETAIL_EVENT = process.env.FINSYNC_DETAIL_EVENT ?? '8'
const PAGES = [
  ['w2-overview', '/'],
  ['w3-events', '/esemenyek'],
  ['w4-event-detail', `/esemenyek/${DETAIL_EVENT}`],
  ['w5-review-queue', '/ellenorzes'],
  ['w6-add-transaction', '/uj-tetel'],
  ['w8-settings', '/beallitasok'],
]

async function run(name, device, { previewOnly = false, doImport = false } = {}) {
  const browser = await chromium.launch({ args: ['--lang=hu-HU'] })
  const context = await browser.newContext({ ...device, locale: 'hu-HU', timezoneId: 'Europe/Budapest' })
  const page = await context.newPage()
  const shot = async (id) => {
    await page.waitForLoadState('networkidle')
    await page.waitForTimeout(600)
    // The phone's bottom bar is sticky to the viewport: grow the viewport to the page height, so the
    // full-page capture shows it once, after the content, instead of in the middle of the page.
    const viewport = page.viewportSize()
    const height = await page.evaluate(() => document.documentElement.scrollHeight)
    await page.setViewportSize({ width: viewport.width, height: Math.max(height, viewport.height) })
    await page.waitForTimeout(200)
    await page.screenshot({ path: `${out}/${id}-${name}.png`, fullPage: true })
    await page.setViewportSize(viewport)
    console.log(`${id}-${name}.png`)
  }

  await page.goto(`${BASE}/`)
  await shot('w1-sign-in')
  await page.fill('#login', 'anna')
  await page.fill('#password', 'finsync-demo-2026')
  await page.click('button[type=submit]')
  await page.waitForTimeout(1500)

  if (previewOnly || doImport) {
    await page.goto(`${BASE}/importalas`)
    await page.waitForLoadState('networkidle')
    await page.setInputFiles('#import-file', csv)
    await page.getByRole('button', { name: 'Ellenőrzés' }).click()
    await page.waitForTimeout(1500)
    await shot('w7-import-preview')
  }
  if (doImport) {
    await page.getByRole('button', { name: /sor importálása/ }).click()
    await page.waitForTimeout(2000)
    await shot('w7-import-result')
  }
  if (!previewOnly) {
    for (const [id, path] of PAGES) {
      await page.goto(`${BASE}${path}`)
      await shot(id)
      if (id === 'w2-overview') {
        // The demo seed puts most purchases in the days before today, so the previous month is fuller.
        const options = await page.locator('#o-month option').evaluateAll((items) => items.map((o) => o.value))
        if (options.length > 1) {
          await page.selectOption('#o-month', options[1])
          await shot('w2-overview-previous-month')
        }
      }
    }
  }
  await browser.close()
}

if (phase === 'pre') {
  await run('mobile', MOBILE, { previewOnly: true })
} else {
  await run('desktop', DESKTOP, { doImport: true })
  await run('mobile', MOBILE)
}
