// Read dimensions before decoding a potentially very large compressed image.
const invalid =
  'Choose a readable JPEG or PNG. Convert HEIC photos to JPEG first.'
export const maxBytes = 4 * 1024 * 1024
export const maxPixels = 8_000_000

function dimensions(data: DataView, mime: string) {
  if (
    mime === 'image/png' &&
    data.byteLength >= 33 &&
    data.getUint32(0) === 0x89504e47 &&
    data.getUint32(4) === 0x0d0a1a0a &&
    data.getUint32(12) === 0x49484452
  ) {
    for (
      let offset = 8;
      offset + 8 <= data.byteLength;
      offset += 12 + data.getUint32(offset)
    ) {
      const tag = data.getUint32(offset + 4)
      if (tag === 0x6163544c)
        throw new Error('Choose a still photograph, not an animation.')
      if (tag === 0x49444154) break
    }
    return [data.getUint32(16), data.getUint32(20)] as const
  }
  if (
    mime === 'image/jpeg' &&
    data.byteLength >= 4 &&
    data.getUint16(0) === 0xffd8
  ) {
    // Walk JPEG segments until a start-of-frame marker supplies height and width.
    let offset = 2
    while (offset + 9 <= data.byteLength && data.getUint8(offset) === 255) {
      offset++
      const marker = data.getUint8(offset)
      if (marker === 255) continue
      if (marker === 0xda || marker === 0xd9) break
      if (
        marker >= 0xc0 &&
        marker <= 0xcf &&
        ![0xc4, 0xc8, 0xcc].includes(marker)
      ) {
        return [data.getUint16(offset + 6), data.getUint16(offset + 4)] as const
      }
      const length = data.getUint16(offset + 1)
      if (length < 2) break
      offset += 1 + length
    }
  }
  throw new Error(invalid)
}

export async function validatePhoto(file: File) {
  if (file.size > maxBytes)
    throw new Error('This photo exceeds 4 MiB. Choose a smaller file.')
  if (!['image/jpeg', 'image/png'].includes(file.type)) throw new Error(invalid)
  const [width, height] = dimensions(
    new DataView(await file.arrayBuffer()),
    file.type,
  )
  if (!width || !height) throw new Error(invalid)
  if (width * height > maxPixels)
    throw new Error(
      'This photo exceeds 8 million pixels. Reduce its resolution and try again.',
    )
}

export async function decodePhoto(url: string) {
  const image = new Image()
  image.src = url
  try {
    await image.decode()
  } catch {
    throw new Error(invalid)
  }
  if (
    !image.naturalWidth ||
    image.naturalWidth * image.naturalHeight > maxPixels
  )
    throw new Error(invalid)
}
