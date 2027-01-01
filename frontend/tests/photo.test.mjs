import test from 'node:test'
import assert from 'node:assert/strict'
import { validatePhoto, maxBytes, maxPixels } from '../src/features/photo.ts'

test('size and pixel limits match the API', () => {
  assert.equal(maxBytes, 4 * 1024 * 1024)
  assert.equal(maxPixels, 8000000)
})
test('reject disguised, empty and unsupported files', async () => {
  for (const type of [
    'image/jpeg',
    'image/png',
    'image/svg+xml',
    'image/heic',
  ]) {
    await assert.rejects(
      validatePhoto(new File(['<svg/>'], 'test.png', { type })),
      /JPEG/,
    )
  }
  await assert.rejects(
    validatePhoto(new File([], 'empty.jpg', { type: 'image/jpeg' })),
    /JPEG/,
  )
})
test('reject oversized file before decode', async () => {
  await assert.rejects(
    validatePhoto(
      new File([Buffer.alloc(maxBytes + 1)], 'test.jpg', {
        type: 'image/jpeg',
      }),
    ),
    /4 MiB/,
  )
})
