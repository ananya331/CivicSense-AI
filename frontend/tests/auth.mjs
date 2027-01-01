import assert from 'node:assert/strict'
import { createHash, randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { chromium } from 'playwright-core'
import { preview } from 'vite'

const root = 'http://127.0.0.1:4317'
const server = await preview({ preview: { port: 4317, strictPort: true } })
let browser
try {
  browser = await chromium.launch({ channel: 'chrome' })
  console.log(browser.version())
  const page = await browser.newPage({ colorScheme: 'light' })
  page.setDefaultTimeout(15000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  const visit = async (path) => {
    await page.goto(root + path)
    await page.locator('main h1').waitFor()
  }
  page.on('response', (r) => {
    if (r.request().method() === 'POST') console.log(r.url(), r.status())
  })
  if (!process.argv.includes('--flow'))
    for (const width of [320, 375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width < 768 ? 812 : 900 })
      for (const route of [
        'login',
        'register',
        'verify-email',
        'forgot-password',
        'reset-password',
      ]) {
        await visit('/' + route)
        for (const theme of ['light', 'dark']) {
          await page
            .locator(theme === 'dark' ? '.site.dark' : '.site:not(.dark)')
            .waitFor()
          assert.ok(
            await page.evaluate(
              () =>
                document.documentElement.scrollWidth <= innerWidth &&
                [...document.querySelectorAll('input,button,main a')].every(
                  (el) => !el.offsetWidth || el.offsetHeight >= 44,
                ),
            ),
            route + ' ' + width,
          )
          if (
            [390, 1440].includes(width) &&
            route === 'login' &&
            process.argv.includes('--screenshots')
          )
            await page.screenshot({
              path: '../docs/preview/login-' + theme + '-' + width + '.png',
            })
          await page.locator('.topbar button.square').first().click()
        }
      }
      console.log(width, 'five pages, both themes passed')
    }
  await page.setViewportSize({ width: 1440, height: 900 })
  const email = randomUUID() + '@example.org'
  const password = randomUUID()
  const field = (name) => page.locator('input[name="' + name + '"]')
  const submit = () => page.locator('form .account-submit').click()
  const code = (purpose) =>
    readFile(
      join(
        process.env.LOCALAPPDATA,
        'CivicSense-AI',
        'mail',
        createHash('sha256').update(email).digest('hex') +
          '-' +
          purpose +
          '.txt',
      ),
      'ascii',
    )
  await visit('/dashboard')
  await page.waitForURL('**/login?next=/dashboard')
  await page.locator('main a[href="/register"]').click()
  await page.waitForURL(root + '/register')
  await page.locator('input[placeholder="name@example.org"]').waitFor()
  await field('email').fill(email)
  await submit()
  await field('code')
    .waitFor()
    .catch(async (e) => {
      console.log(
        await page.locator('form [role=alert]').allTextContents(),
        await page.locator('form').evaluate((f) => f.checkValidity()),
      )
      throw e
    })
  await field('name').fill('Test Citizen')
  await field('code').fill(await code('verify'))
  await field('password').fill(password)
  await submit()
  await page.getByText('Email verified.', { exact: false }).waitFor()
  await visit('/login?next=https://example.invalid/')
  await field('email').fill(email)
  await field('password').fill(randomUUID())
  await page.keyboard.press('Tab')
  assert.ok(await page.locator('.pass-field button:focus-visible').count())
  await page.keyboard.press('Enter')
  assert.equal(await field('password').getAttribute('type'), 'text')
  await submit()
  await page.locator('form [role=alert]').waitFor()
  await field('password').fill(password)
  await submit()
  await page.waitForURL(root + '/dashboard')
  await page.reload()
  await page.getByText('Citizen account', { exact: true }).waitFor()
  assert.ok(
    !(await page.evaluate(() => document.cookie.includes('civic_session'))),
  )
  await visit('/admin')
  await page.getByText('This action is unavailable for your account.').waitFor()
  await page.getByRole('button', { name: 'Logout' }).click()
  await page.waitForURL('**/login?next=/admin')
  await visit('/dashboard')
  await page.waitForURL('**/login?next=/dashboard')
  await visit('/forgot-password')
  await field('email').fill(email)
  await submit()
  await field('code')
    .waitFor()
    .catch(async (e) => {
      console.log(
        await page.locator('form [role=alert]').allTextContents(),
        await page.locator('form').evaluate((f) => f.checkValidity()),
      )
      throw e
    })
  await field('code').fill(await code('reset'))
  const fresh = randomUUID()
  await field('password').fill(fresh)
  await submit()
  await page.getByText('Password changed.', { exact: false }).waitFor()
  await visit('/login')
  await field('email').fill(email)
  await field('password').fill(fresh)
  await submit()
  await page.getByText('Citizen account', { exact: true }).waitFor()
  await page.context().clearCookies()
  await page.reload()
  await page.waitForURL('**/login?next=/dashboard')
  assert.deepEqual(errors, [])
  console.log(
    'Real account, verification, recovery, safe return, denial, refresh and logout passed',
  )
} finally {
  await browser?.close()
  await server.httpServer.close()
}
