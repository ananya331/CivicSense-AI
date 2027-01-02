// Render the existing brand vector. No external assets or image uploads.
import { chromium } from 'playwright-core'
import { readFile, writeFile } from 'node:fs/promises'
const browser = await chromium.launch({ channel: 'chrome' })
try {
  const page = await browser.newPage()
  const mark = (await readFile('public/mark.svg', 'utf8')).replace(
    '<svg ',
    '<svg width="512" height="512" ',
  )
  for (const [name, size] of [
    ['icon-192', 192],
    ['icon-512', 512],
    ['maskable-512', 512],
    ['apple-touch-icon', 180],
  ]) {
    const png = await page.evaluate(
      async ({ name, size, mark }) => {
        const canvas = document.createElement('canvas')
        canvas.width = canvas.height = size
        const ctx = canvas.getContext('2d')
        const image = new Image()
        image.src = 'data:image/svg+xml;base64,' + btoa(mark)
        await image.decode()
        const margin = name.includes('maskable') ? size * 0.22 : size * 0.06
        ctx.fillStyle = '#0f172a'
        ctx.fillRect(0, 0, size, size)
        ctx.drawImage(
          image,
          margin,
          margin,
          size - 2 * margin,
          size - 2 * margin,
        )
        return canvas.toDataURL().split(',')[1]
      },
      { name, size, mark },
    )
    await writeFile('public/' + name + '.png', Buffer.from(png, 'base64'))
  }
} finally {
  await browser.close()
}
