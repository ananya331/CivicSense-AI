import assert from 'node:assert/strict'
import { ids } from '../src/features/issues.ts'
const origin = 'http://127.0.0.1:4317'
const paths = [
  '/',
  '/about',
  '/categories',
  ...ids.map((id) => '/categories/' + id),
  '/how-it-works',
  '/explore',
  '/report',
  '/help',
  '/contact',
  '/privacy',
  '/terms',
  '/guide',
  '/missing',
]

export async function checkRoutes(page, width, capture, output) {
  const titles = new Set(),
    descriptions = new Set()
  for (const path of paths) {
    await page.goto(origin + path)
    await page.locator('main h1').waitFor()
    if (path === '/guide') await page.locator('dialog[open]').waitFor()
    await page.evaluate(async () => {
      await document.fonts.ready
      await Promise.all([...document.images].map((image) => image.decode()))
    })
    const meta = await page.evaluate(() => ({
      title: document.title,
      desc: document.querySelector('meta[name=description]')?.content,
      current: document.querySelector(
        'nav a[aria-current=page], footer a[aria-current=page]',
      )?.pathname,
      links: [...document.links]
        .filter((a) => a.origin === location.origin)
        .map((a) => a.pathname),
    }))
    assert.ok(meta.title && meta.desc, path)
    assert.equal(await page.locator('a[href*="/technology"]').count(), 0)
    assert.equal(await page.locator('main h1').count(), 1)
    assert.equal(
      await page.locator('meta[property="og:title"]').getAttribute('content'),
      meta.title,
    )
    titles.add(meta.title)
    descriptions.add(meta.desc)
    if (!['/missing', '/guide'].includes(path))
      assert.equal(
        meta.current,
        path.startsWith('/categories/') ? '/categories' : path,
      )
    for (const target of meta.links)
      assert.ok(
        ['/login', '/register'].includes(target) ||
          paths.includes(target) ||
          ids.some((id) => target === '/guide/' + id) ||
          target.startsWith('/assets/'),
        target,
      )
    if (path === '/missing') assert.match(meta.title, /not found/)
    for (const theme of ['dark', 'light']) {
      if (theme === 'light') {
        if (path === '/guide') {
          await page.keyboard.press('Escape')
          await page.locator('dialog').waitFor({ state: 'detached' })
        }
        await page.getByRole('button', { name: 'Use light theme' }).click()
        if (path === '/guide') {
          await page.locator('main .actions a[href="/guide"]').click()
          await page.locator('dialog[open]').waitFor()
        }
      }
      await page
        .locator(theme === 'dark' ? '.site.dark' : '.site:not(.dark)')
        .waitFor()
      const problems = await page.evaluate(() => {
        const small = [
          ...document.querySelectorAll(
            'header a, footer a, button, input, textarea, select,summary,main a:not(figcaption a)',
          ),
        ].filter((el) => el.offsetWidth && el.offsetHeight < 44)
        return [
          document.documentElement.scrollWidth > innerWidth,
          ...small.map((el) => el.outerHTML.slice(0, 70)),
        ]
      })
      assert.deepEqual(
        problems,
        [false],
        path + ' ' + width + ' ' + JSON.stringify(problems),
      )
      if (capture && [1440, 390].includes(width)) {
        const slug = path.slice(1).replace('/', '-') || 'home'
        await page.screenshot({
          path: output + '/' + slug + '-' + theme + '-' + width + '.jpg',
          type: 'jpeg',
          quality: 85,
          fullPage: path !== '/guide',
        })
      }
    }
    if (path === '/guide') {
      await page.getByRole('button', { name: 'Close guide' }).click()
      await page.locator('dialog').waitFor({ state: 'detached' })
    }
    await page.getByRole('button', { name: 'Use dark theme' }).click()
  }
  assert.equal(titles.size, paths.length)
  assert.equal(descriptions.size, paths.length)
  await page.goto(origin + '/categories/pothole')
  await page.reload()
  await page.locator('h1', { hasText: 'Potholes' }).waitFor()
  await page.evaluate(() => scrollTo(0, document.documentElement.scrollHeight))
  const position = await page.evaluate(() => scrollY)
  await page.locator('footer a[href="/terms"]').click()
  await page.waitForURL(origin + '/terms')
  await page.locator('main:focus').waitFor()
  await page.waitForFunction(() => scrollY === 0)
  await page.goBack()
  await page.locator('h1', { hasText: 'Potholes' }).waitFor()
  await page.waitForFunction((y) => Math.abs(scrollY - y) < 2, position)
  await page.goForward()
  await page.locator('h1', { hasText: 'Terms' }).waitFor()
  await page.goto(origin + '/categories/unknown')
  await page.locator('h1', { hasText: 'Page not found' }).waitFor()
  await page.goto(origin + '/technology')
  await page.locator('h1', { hasText: 'Page not found' }).waitFor()
  if (width === 1440) {
    for (const id of ids) {
      await page.goto(origin + '/guide/' + id)
      await page.locator('dialog[open]').waitFor()
      assert.equal(await page.locator('#category').inputValue(), id)
    }
  }
}
