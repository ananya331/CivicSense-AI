import { execFileSync } from 'node:child_process'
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
  const capture = async (label) => {
    if (process.env.CIVIC_QA_DIR) {
      const {width} = page.viewportSize()
      await page.screenshot({path:join(process.env.CIVIC_QA_DIR,label+'-'+width+'.png')})
    }
  }
  page.on('pageerror', (e) => errors.push(e.message))
  const visit = async (path) => {
    await page.goto(root + path)
    await page.locator('main h1').waitFor()
  }
  page.on('response', (r) => {
    if (r.request().method() === 'POST') console.log(r.url(), r.status())
  })
  if (!process.argv.includes('--flow') || process.env.CIVIC_PUBLIC_QA)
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
            route === 'login'
          ) await capture('login-' + theme)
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
  if (process.argv.includes('--citizen')) {
    await page.setViewportSize({ width: 390, height: 844 })
    await page.context().grantPermissions(['geolocation'])
    await page.context().setGeolocation({ latitude: 22.56, longitude: 88.35 })
    await page.locator('main a[href="/report"]').click()
    await page.getByText(/Choose manually/).waitFor()
    await capture('report')
    const fillReport = async () => {
      await page.locator('#issue').selectOption('pothole')
      await page.locator('#description').fill('Synthetic test only')
      await page.locator('#location').fill('Test locality')
      await page.locator('#ward').selectOption('144')
      await page.locator('#pin').fill('700001')
    }
    await fillReport()
    await page.getByText('Use current location').click()
    await page.getByText('Remove GPS').waitFor()
    await page
      .locator('input[capture]')
      .setInputFiles('../docs/vision/fixture-phone.png')
    await page.locator('.preview').waitFor()
    await page.getByText('Cover faces and plates').click()
    await page.getByRole('button', {name:'Square 1',exact:true}).click()
    assert.ok(await page.getByText('Submit report', {exact:true}).isDisabled())
    if (process.env.CIVIC_QA_DIR) {
      for (const width of [1440,390]) {
        await page.setViewportSize({width,height:900})
        await page.locator('.mask-editor').screenshot({path:join(process.env.CIVIC_QA_DIR, 'mask-'+width+'.png')})
      }
    }
    await page.getByText('Apply cover').click()
    await page.getByText('redacted.jpg').waitFor()
    assert.ok(await page.locator('.preview').evaluate(async img => {
      await img.decode()
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')
      ctx.drawImage(img,0,0)
      return ctx.getImageData(4,4,1,1).data[0] < 10
    }))
    await page.getByText('Submit report', { exact: true }).click()
    await page.locator('figure img').waitFor()
    await page.locator('summary').click()
    const pdf = page.waitForEvent('download')
    await page.locator('details textarea').fill('Synthetic বাংলা हिन्दी test')
    await page.getByText('Download PDF').click()
    const content = await readFile(await (await pdf).path())
    assert.equal(content.subarray(0, 4).toString(), '%PDF')
    if (process.env.CIVIC_QA_DIR) {
      for (const width of [390,1440]) {
        await page.setViewportSize({width,height:900})
        await page.locator('details').screenshot({path:join(process.env.CIVIC_QA_DIR, 'draft-'+width+'.png')})
      }
    }
    await page.evaluate(() => { window.print = () => { document.body.dataset.printed = 'yes' } })
    await page.getByText('Print or save text PDF').click()
    assert.equal(await page.locator('body').getAttribute('data-printed'), 'yes')
    await page.emulateMedia({media:'print'})
    assert.ok(await page.locator('.print-draft').isVisible())
    assert.ok(!(await page.locator('details textarea').isVisible()))
    assert.match(await page.locator('.print-draft').innerText(), /বাংলা/)
    await page.emulateMedia({media:'screen'})
    await page.locator('[name=note]').fill('Test observation')
    await field('reference').fill('Synthetic only')
    await page
      .locator('input[type=file]')
      .first()
      .setInputFiles('../docs/vision/fixture-phone.png')
    await page.locator('.preview').waitFor()
    await page.getByText('Save follow-up').click()
    await page.locator('article img').waitFor()
    await page.reload()
    await page.locator('article img').waitFor()
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    )
    await visit('/report')
    await fillReport()
    await page.context().clearPermissions()
    await page.context().grantPermissions([],{origin:root})
    assert.equal(await page.evaluate(async ()=>(await navigator.permissions.query({name:'geolocation'})).state),'denied')
    await page.getByText('Use current location').click()
    await page.getByText(/Location unavailable/).waitFor()
    await page.getByText('Submit report', { exact: true }).click()
    await page.getByText('Platform timeline').waitFor()
    await page.getByText('Back to list').click()
    await page.getByText('2 reports').waitFor()
    for(const width of [320,375,390,430,768,1024,1440,390]){
      await page.setViewportSize({width,height:844})
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'citizen '+width)
      if ([390,1440].includes(width)) await capture('citizen')
    }
    if (process.env.CIVIC_PREVIEWS) await page.screenshot({
      path: '../docs/preview/citizen-fixture-390.png',
      fullPage: true,
    })
    console.log(
      'Citizen upload, PDF, follow-up, private refresh and text-only report passed',
    )
  }
  assert.deepEqual(
    await page.evaluate(async () => {
      const urls = []
      for (const name of await caches.keys())
        for (const r of await (await caches.open(name)).keys()) urls.push(r.url)
      return urls
    }),
    [root + '/offline.html'],
  )
  await page.context().clearCookies()
  await page.reload()
  await page.waitForURL('**/login?next=/dashboard')
  if (process.argv.includes('--citizen')) {
    await page.setViewportSize({ width: 1440, height: 900 })
    await visit('/login')
    await field('email').fill(process.env.TEST_LOGIN)
    await field('password').fill(process.env.TEST_PASS)
    await page.locator('main summary').click()
    const otp = execFileSync(
      process.env.TEST_PYTHON,
      [
        '-c',
        'import pyotp,time,os;time.sleep(4) if time.time()%30>26 else None;print(pyotp.TOTP(os.environ["TEST_SEED"]).now())',
      ],
      { encoding: 'utf8' },
    ).trim()
    await field('otp').fill(otp)
    await submit()
    await page.waitForURL(root + '/admin')
    await page.getByText('2 reports', { exact: true }).waitFor()
    await page.getByText('Analytics & area map').click()
    if (process.env.CIVIC_PREVIEWS) await page.screenshot({ path: '../docs/preview/admin-fixture-1440.png' })
    for(const width of [320,375,390,430,768,1024,1440]){
      await page.setViewportSize({width,height:900})
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'administrator '+width)
      if ([390,1440].includes(width)) await capture('admin')
    }
    const csv = page.waitForEvent('download')
    await page.getByText('Download trends CSV').click()
    assert.match(await readFile(await (await csv).path(), 'utf8'), /Month/)
    await page.getByText('Audit history').click()
    await page.locator('details article').first().waitFor()
    await page.locator('[name=q]').fill('Test locality')
    await page.getByText('Apply filters').click()
    await page.locator('.case-line').first().click()
    await page.locator('[name=reason]').fill('Synthetic comparison')
    page.once('dialog', (d) => d.accept())
    await page.getByText('Confirm link').click()
    await page.getByText('Undo link').waitFor()
    await page.getByText('Undo link').click()
    await page.getByText('Confirm link').waitFor()
    await page.getByText('Update status').click()
    await page.locator('article strong', { hasText: 'in review' }).waitFor()
    console.log(
      'Admin MFA, analytics export, audit, search, reversible duplicate review and status passed',
    )
  }
  assert.deepEqual(errors, [])
  console.log(
    'Real account, verification, recovery, safe return, denial, refresh and logout passed',
  )
} finally {
  await browser?.close()
  await server.httpServer.close()
}
