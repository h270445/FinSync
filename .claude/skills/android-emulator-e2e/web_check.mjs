// Web check of the android-emulator-e2e skill (case H): the events the emulator sent, seen in the web app.
//
// Runs after cases A–G, with the API still on the test database and `npm run dev` on port 5173.
// Signs in as the test member, checks W2, W3 and W4 on desktop and mobile, checks that the
// marketing notification of case C never reached the web, then checks the failed sign-in limit
// (ADR 0014) with a made-up login, so the test member is never blocked.
//
//   $env:FINSYNC_E2E_PASSWORD = <the password set in step 5>   # never printed
//   node .claude/skills/android-emulator-e2e/web_check.mjs <user> <output folder>
//
// Needs Playwright with Chromium (`npm i -g playwright`, `npx playwright install chromium`).
// Prints one PASS/FAIL line per check and exits with 1 if any check failed.
import { createRequire } from 'node:module'
import { mkdirSync } from 'node:fs'
import { join } from 'node:path'

const require = createRequire(import.meta.url)
let chromium
try {
  ;({ chromium } = require('playwright'))
} catch {
  // A global install is not on Node's module path by default on Windows.
  const { execSync } = await import('node:child_process')
  const globalRoot = execSync('npm root -g').toString().trim()
  ;({ chromium } = createRequire(join(globalRoot, 'noop.js'))('playwright'))
}

const [user, out] = process.argv.slice(2)
const password = process.env.FINSYNC_E2E_PASSWORD
if (!user || !out || !password) {
  console.error('usage: FINSYNC_E2E_PASSWORD=... node web_check.mjs <user> <output folder>')
  process.exit(2)
}
mkdirSync(out, { recursive: true })
const BASE = process.env.FINSYNC_WEB ?? 'http://localhost:5173'
// The merchants of cases A, B and E, and the text of case C, which must never become an event.
const EXPECTED = ['PELDABOLT KFT', 'Minta Anna', 'MINTA PEKSEG']
const DROPPED = 'Nyerj'
const DEVICES = {
  desktop: { viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 },
  mobile: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
}

const results = []
function check(name, ok, detail = '') {
  results.push(ok)
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? `  (${detail})` : ''}`)
}

async function signIn(page, login, secret) {
  await page.goto(`${BASE}/`)
  await page.locator('#login').fill(login)
  await page.locator('#password').fill(secret)
  const response = page.waitForResponse((r) => r.url().endsWith('/v1/session') && r.request().method() === 'POST')
  await page.locator('button[type=submit]').click()
  return (await response).status()
}

const browser = await chromium.launch({ args: ['--lang=hu-HU'] })
try {
  for (const [label, device] of Object.entries(DEVICES)) {
    const context = await browser.newContext({ ...device, locale: 'hu-HU', timezoneId: 'Europe/Budapest' })
    const page = await context.newPage()
    const problems = []
    page.on('console', (m) => m.type() === 'error' && problems.push(`console: ${m.text()}`))
    page.on('pageerror', (e) => problems.push(`page error: ${e.message}`))
    page.on('response', (r) => r.url().includes('/v1/') && r.status() >= 500 && problems.push(`${r.status()} ${r.url()}`))

    const status = await signIn(page, user, password)
    const overview = page.getByRole('heading', { name: 'Áttekintés' })
    const signedIn = status === 200 && (await overview.waitFor({ timeout: 10_000 }).then(() => true, () => false))
    check(`${label}: W1 sign-in as ${user}, W2 opens`, signedIn, `POST /v1/session ${status}`)
    if (!signedIn) {
      await page.screenshot({ path: join(out, `${label}-w1-failed.png`) })
      await context.close()
      continue
    }
    // The 401 of the session probe before signing in is expected; count problems from here on.
    problems.length = 0
    await page.waitForLoadState('networkidle')
    await page.screenshot({ path: join(out, `${label}-w2-overview.png`), fullPage: true })

    await page.goto(`${BASE}/esemenyek`)
    await page.waitForLoadState('networkidle')
    const text = await page.locator('main').innerText()
    const missing = EXPECTED.filter((merchant) => !text.includes(merchant))
    check(`${label}: W3 lists the events of cases A, B and E`, missing.length === 0, missing.length ? `missing: ${missing.join(', ')}` : EXPECTED.join(', '))
    check(`${label}: W3 has nothing from case C`, !text.includes(DROPPED))
    check(`${label}: W3 shows the source "Értesítés"`, text.includes('Értesítés'))
    await page.screenshot({ path: join(out, `${label}-w3-events.png`), fullPage: true })

    // W3 renders a table on desktop and cards on mobile; click the visible link.
    await page.locator('a:visible', { hasText: 'PELDABOLT KFT' }).first().click()
    await page.waitForLoadState('networkidle')
    const detail = await page.locator('main').innerText()
    check(`${label}: W4 of PELDABOLT KFT shows the amount and the notification source`, /4\s?990/.test(detail) && detail.includes('Értesítés'))
    await page.screenshot({ path: join(out, `${label}-w4-event-detail.png`), fullPage: true })

    check(`${label}: no console error, page error or 5xx answer`, problems.length === 0, problems.slice(0, 3).join('; '))
    await context.close()
  }

  // ADR 0014: five failures of one login from one address are answered 401, the sixth 429 with a
  // Hungarian message. A made-up login, so the test member above is never blocked.
  const context = await browser.newContext({ ...DEVICES.desktop, locale: 'hu-HU' })
  const page = await context.newPage()
  const login = `nincs-ilyen-${Date.now()}`
  const statuses = []
  for (let i = 0; i < 6; i += 1) statuses.push(await signIn(page, login, 'rossz-jelszo-123'))
  const alert = await page.getByRole('alert').innerText().catch(() => '')
  check('sign-in limit: five 401 answers, then 429', statuses.slice(0, 5).every((s) => s === 401) && statuses[5] === 429, statuses.join(', '))
  check('sign-in limit: Hungarian message on W1', alert.startsWith('Túl sok sikertelen próbálkozás'), alert)
  await page.screenshot({ path: join(out, 'desktop-w1-sign-in-limit.png') })
  await context.close()
} finally {
  await browser.close()
}

const failed = results.filter((ok) => !ok).length
console.log(failed ? `\n${failed} of ${results.length} web checks failed.` : `\nAll ${results.length} web checks passed.`)
process.exit(failed ? 1 : 0)
