import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'
import { preview } from 'vite'
const server = await preview({ preview: { port: 4317, strictPort: true } })
const browser = await chromium.launchPersistentContext('', {
  channel: 'chrome',
  viewport: { width: 390, height: 844 },
  hasTouch: true,
  isMobile: true,
})
try {
  const page = await browser.newPage()
  const root = 'http://127.0.0.1:4317'
  await page.goto(root + '/report')
  await page.locator('#description').fill('Test only')
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => true))
  const cdp = await page.context().newCDPSession(page)
  await cdp.send('Page.enable')
  const { installabilityErrors: errors } = await cdp.send(
    'Page.getInstallabilityErrors',
  )
  console.log('Chrome installability', errors)
  assert.deepEqual(errors, [])
  for (const width of [320, 375, 390, 430, 768, 844, 1024, 1440]) {
    await page.setViewportSize({ width, height: width === 844 ? 390 : 850 })
    for (const [lang, title] of [
      ['hi', 'समस्या बताएँ'],
      ['bn', 'সমস্যা জানান'],
      ['en', 'Report an issue'],
    ]) {
      if (width < 960) await page.locator('.menu').click()
      await page.locator('nav select').selectOption(lang)
      if (width < 960) await page.locator('.menu').click()
      assert.equal(await page.locator('h1').innerText(), title)
      assert.equal(await page.locator('#description').inputValue(), 'Test only')
      for (let i = 0; i < 2; i++) {
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
          lang + ' ' + width,
        )
        if (process.env.CIVIC_PREVIEWS && width === 390 && lang === 'bn' && i === 1)
          await page.screenshot({
            path: '../docs/preview/report-bn-390.png',
            fullPage: true,
          })
        await page.locator('.topbar .square').first().click()
      }
    }
    console.log(width, 'three languages in two themes passed')
  }
  await page.reload()
  await page.locator('#description').waitFor()
  assert.equal(await page.locator('#description').inputValue(), '')
  const cached = await page.evaluate(async () => {
    const urls = []
    for (const name of await caches.keys())
      for (const r of await (await caches.open(name)).keys()) urls.push(r.url)
    return urls
  })
  assert.deepEqual(cached, [root + '/offline.html'])
  await page.context().setOffline(true)
  await page.goto(root + '/dashboard')
  await page.getByText('You’re offline').waitFor()
  assert.equal(
    await page.evaluate(async () =>
      fetch('/api/auth/session')
        .then(() => true)
        .catch(() => false),
    ),
    false,
  )
  console.log(
    'Offline navigation, private API isolation and public cache allowlist passed',
  )
} finally {
  await browser.close()
  await server.httpServer.close()
}
