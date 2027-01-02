import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'
import { chromium } from 'playwright-core'
import { preview } from 'vite'
import { checkRoutes } from './routes.mjs'
import { checkDraft } from './report.mjs'

const output = '../docs/preview'
const capture = process.argv.includes('--screenshots')
if (capture) await mkdir(output, { recursive: true })
const server = await preview({
  preview: { host: '127.0.0.1', port: 4317, strictPort: true, open: false },
})
let browser
try {
  browser = await chromium.launch({ channel: 'chrome', headless: true })
  console.log('Chrome', browser.version())
  const failures = []
  for (const [width, height] of [
    [320, 568],
    [375, 812],
    [390, 844],
    [430, 932],
    [768, 1024],
    [844, 390],
    [1024, 768],
    [1440, 900],
  ]) {
    const mobile = width < 960
    const page = await browser.newPage({
      viewport: { width, height },
      colorScheme: 'light',
      hasTouch: mobile,
      isMobile: mobile,
      reducedMotion: 'reduce',
    })
    page.setDefaultTimeout(15000)
    page.on('pageerror', (error) => failures.push(error.message))
    page.on('request', (request) => {
      if (request.url().startsWith('blob:')) return
      if (!request.url().startsWith('http://127.0.0.1:4317/'))
        failures.push(request.url())
    })
    await page.goto('http://127.0.0.1:4317/')
    await page.evaluate(async () => {
      await document.fonts.ready
      await document.querySelector('.city').decode()
    })
    const fit = async () =>
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        'overflow ' + width,
      )
    const snap = async (name) => {
      if (capture && [390, 1440].includes(width))
        await page.screenshot({
          path: output + '/' + name + '-' + width + '.png',
          fullPage: name === 'landing' || name.startsWith('photo-'),
        })
    }
    await fit()
    assert.ok(
      await page.evaluate(() =>
        Array.from(
          document.querySelectorAll(
            'header a,header button,.actions a,.categories a,summary',
          ),
        ).every((el) => !el.offsetWidth || el.offsetHeight >= 44),
      ),
    )
    await snap('landing')
    if (process.env.CIVIC_QA_DIR && [390,1440].includes(width))
      await page.screenshot({path:process.env.CIVIC_QA_DIR+'/home-'+width+'.png'})
    await page.keyboard.press('Tab')
    assert.ok(
      await page
        .locator('.skip')
        .evaluate((el) => el.matches(':focus-visible')),
    )
    const button = (name) => page.getByRole('button', { name, exact: true })
    if (mobile) {
      await button('Open menu').tap()
      await fit()
      await snap('navigation')
      assert.ok(await page.locator('nav').isVisible())
      await page.locator('nav a:first-child:focus').waitFor()
      await page.keyboard.press('Escape')
      assert.ok(
        await button('Open menu').evaluate(
          (el) => el === document.activeElement,
        ),
      )
      await button('Open menu').tap()
    }
    await page.locator('nav a[href="/how-it-works"]').click()
    await page
      .getByRole('heading', { level: 1, name: 'How it works' })
      .waitFor()
    await page.locator('footer a[href="/help"]').click()
    await page.locator('summary').first().click()
    assert.equal(await page.locator('details[open]').count(), 1)
    await page.getByRole('searchbox').fill('zzznoresult')
    await button('Clear search').click()
    await page.locator('header .brand').click()
    await page.waitForURL('http://127.0.0.1:4317/')
    await page.locator('.city').waitFor()
    await checkDraft(page, width, snap)
    await page.locator('main .actions a[href="/guide"]').click()
    await page.locator('dialog[open]').waitFor()
    await page.locator('#category').selectOption('pothole')
    await page.getByText(/Stay out of traffic/).waitFor()
    await fit()
    await snap('guide')
    await page.keyboard.press('Escape')
    await page.locator('dialog').waitFor({ state: 'detached' })
    for (let i = 0; i < 6; i++) {
      await page.locator('.categories a').nth(i).click()
      await page.locator('.detail a[href^="/guide/"]').click()
      await page.locator('dialog[open]').waitFor()
      assert.ok(await page.locator('#category').inputValue())
      await button('Back to overview').click()
    }
    await button('Use dark theme').click()
    await page.goto('http://127.0.0.1:4317/')
    await page.reload()
    await button('Use light theme').waitFor()
    await page.evaluate(async () => {
      scrollTo(0, 0)
      await document.fonts.ready
    })
    await fit()
    await snap('dark')
    await checkRoutes(page, width, capture, output)
    console.log(width, height, 'passed')
    await page.close()
  }
  assert.deepEqual(failures, [])
} finally {
  await browser?.close()
  server.httpServer.close()
}
