import assert from 'node:assert/strict'

// Build a labelled image from public artwork in memory. No camera or private file access.
async function sample(page) {
  await page.locator('.city').evaluate((image) => image.decode())
  const base64 = await page.evaluate(() => {
    const canvas = document.createElement('canvas')
    canvas.width = 720
    canvas.height = 480
    const ctx = canvas.getContext('2d')
    ctx.drawImage(document.querySelector('.city'), 0, 0, 720, 480)
    ctx.fillStyle = '#0f172a'
    ctx.fillRect(0, 422, 720, 58)
    ctx.fillStyle = 'white'
    ctx.font = 'bold 26px sans-serif'
    ctx.fillText('TEST ONLY  /  Kolkata illustration', 22, 460)
    return canvas.toDataURL('image/jpeg').split(',')[1]
  })
  return {
    name: 'illustration-test.jpg',
    mimeType: 'image/jpeg',
    buffer: Buffer.from(base64, 'base64'),
  }
}

export async function checkDraft(page, width, snap) {
  const jpeg = await sample(page)
  const mobile = width < 960
  const requests = []
  const monitor = (req) => {
    if (!req.url().startsWith('blob:'))
      requests.push(req.method() + ' ' + req.url())
  }
  await page.locator('main a[href="/report"]').click()
  await page.locator('.drop').waitFor()
  await page.evaluate(() => {
    window.liveUrls = new Set()
    const create = URL.createObjectURL.bind(URL),
      revoke = URL.revokeObjectURL.bind(URL)
    URL.createObjectURL = (blob) => {
      const url = create(blob)
      window.liveUrls.add(url)
      return url
    }
    URL.revokeObjectURL = (url) => {
      window.liveUrls.delete(url)
      revoke(url)
    }
  })
  const count = async (expected) =>
    page.waitForFunction((n) => window.liveUrls.size === n, expected)
  const button = (name) => page.getByRole('button', { name, exact: true })
  const gallery = page.locator('input[type=file]:not([capture])')
  const preview = page.locator('.preview')
  const error = page.getByRole('alert')
  const fileButton = button(mobile ? 'Gallery' : 'Browse files')
  page.on('request', monitor)
  const pick = async (trigger, file, touch = false) => {
    const pending = page.waitForEvent('filechooser')
    if (touch) await trigger.tap()
    else {
      await trigger.focus()
      await trigger.press('Enter')
    }
    const chooser = await pending
    assert.equal(chooser.isMultiple(), false)
    await chooser.setFiles(file)
  }
  await pick(fileButton, jpeg, mobile)
  await preview.waitFor()
  await preview.evaluate((el) => el.decode())
  await count(1)
  await page.selectOption('#issue', 'road_damage')
  await page.fill('#description', 'Synthetic example only · सड़क · রাস্তা')
  await page.fill('#location', 'Example locality, Kolkata')
  await page.evaluate(() => scrollTo(0, 0))
  await snap('photo-preview')
  await button('Use dark theme').click()
  await page.evaluate(() => scrollTo(0, 0))
  await snap('photo-preview-dark')
  await gallery.setInputFiles({
    name: 'phone.heic',
    mimeType: 'image/heic',
    buffer: Buffer.from('test'),
  })
  await error.getByText(/HEIC/).waitFor()
  await count(1)
  await snap('photo-error-dark')
  await button('Use light theme').click()
  await page.evaluate(() => scrollTo(0, 0))
  await snap('photo-error')
  await page.locator('.drop').evaluate((el) => {
    const transfer = new DataTransfer()
    for (const name of ['one.jpg', 'two.jpg'])
      transfer.items.add(new File(['test'], name, { type: 'image/jpeg' }))
    el.dispatchEvent(
      new DragEvent('drop', {
        bubbles: true,
        cancelable: true,
        dataTransfer: transfer,
      }),
    )
  })
  await error.getByText(/one photo/).waitFor()
  await gallery.setInputFiles({ ...jpeg, buffer: Buffer.alloc(4194305) })
  await error.getByText(/4 MiB/).waitFor()
  const corrupt = jpeg.buffer.subarray(
    0,
    jpeg.buffer.indexOf(Buffer.from([255, 218])) + 2,
  )
  await gallery.setInputFiles({ ...jpeg, buffer: corrupt })
  await error.getByText(/readable/).waitFor()
  await count(1)
  const png = await page.evaluate(() => {
    const canvas = document.createElement('canvas')
    canvas.width = 4001
    canvas.height = 2000
    return canvas.toDataURL().split(',')[1]
  })
  await gallery.setInputFiles({
    name: 'large.png',
    mimeType: 'image/png',
    buffer: Buffer.from(png, 'base64'),
  })
  await error.getByText(/8 million/).waitFor()
  const first = await preview.getAttribute('src')
  await pick(button('Replace'), { ...jpeg, name: 'replacement.jpg' })
  await page.getByText('replacement.jpg').waitFor()
  assert.notEqual(first, await preview.getAttribute('src'))
  await count(1)
  await button('Remove').click()
  await count(0)
  if (mobile) {
    assert.equal(
      await page.locator('input[capture]').getAttribute('capture'),
      'environment',
    )
    await pick(button('Take photo'), jpeg, true)
    await preview.waitFor()
    await button('Remove').click()
    await count(0)
  }
  await page.locator('.drop').evaluate((el) => {
    const canvas = document.createElement('canvas')
    const bytes = Uint8Array.from(atob(canvas.toDataURL().split(',')[1]), (c) =>
      c.charCodeAt(0),
    )
    const transfer = new DataTransfer()
    transfer.items.add(
      new File([bytes], 'drop-test.png', { type: 'image/png' }),
    )
    for (const type of ['dragover', 'drop'])
      el.dispatchEvent(
        new DragEvent(type, {
          bubbles: true,
          cancelable: true,
          dataTransfer: transfer,
        }),
      )
  })
  await page.getByText('drop-test.png').waitFor()
  await count(1)
  assert.equal(await page.inputValue('#issue'), 'road_damage')
  assert.equal(
    await page.evaluate(() =>
      JSON.stringify([localStorage, sessionStorage]).includes(
        'Example locality',
      ),
    ),
    false,
  )
  page.once('dialog', (dialog) => dialog.accept())
  await button('Clear draft').click()
  await count(0)
  assert.equal(await page.inputValue('#location'), '')
  await gallery.setInputFiles(jpeg)
  await count(1)
  await preview.waitFor()
  assert.deepEqual(requests, [])
  page.off('request', monitor)
  await page.locator('header .brand').click()
  await page.waitForURL('http://127.0.0.1:4317/')
  await page.locator('.drop').waitFor({state:'detached'})
  await count(0)
  await page.goBack()
  await page.locator('#location').waitFor()
  assert.equal(await page.inputValue('#description'), '')
  assert.equal(await preview.count(), 0)
  await page.goForward()
  await page.locator('.categories a').first().click()
  await page.locator('.detail .primary').click()
  await page.locator('#issue').waitFor()
  assert.equal(await page.inputValue('#issue'), 'pothole')
  await page.locator('header .brand').click()
}
