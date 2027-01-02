import { download } from './records'

// Rasterize locally so the browser shapes Bengali and Devanagari with installed fonts.
export function savePdf(subject: string, body: string) {
  const canvas = document.createElement('canvas')
  canvas.width = 1240
  canvas.height = 1754
  const c = canvas.getContext('2d')!
  const pages: Uint8Array[] = []
  let y = 0
  function start() {
    c.fillStyle = '#fff'
    c.fillRect(0, 0, 1240, 1754)
    c.fillStyle = '#07685f'
    c.fillRect(90, 80, 1060, 6)
    c.font = 'bold 34px sans-serif'
    c.fillText('CivicSense AI    /    Citizen-prepared report', 90, 150)
    c.font = '22px sans-serif'
    c.fillText(
      'Independent record • No municipal submission     /     ' +
        (pages.length + 1),
      90,
      1670,
    )
    c.fillStyle = '#0f172a'
    c.font = '30px sans-serif'
    y = 240
  }
  function finish() {
    const bytes = atob(canvas.toDataURL('image/jpeg', 0.92).split(',')[1]!)
    pages.push(Uint8Array.from(bytes, (ch) => ch.charCodeAt(0)))
  }
  function line(s: string) {
    if (y > 1580) {
      finish()
      start()
    }
    c.fillText(s, 90, y, 1060)
    y += 48
  }
  start()
  const graphemes = new Intl.Segmenter(undefined, { granularity: 'grapheme' })
  for (const paragraph of (subject + '\n\n' + body).split('\n')) {
    let row = ''
    for (const { segment } of graphemes.segment(paragraph)) {
      if (c.measureText(row + segment).width > 1060) {
        line(row)
        row = ''
      }
      row += segment
    }
    line(row)
  }
  finish()
  // PDF streams contain only JPEG bytes and fixed drawing instructions.
  const chunks: BlobPart[] = []
  const offsets: number[] = []
  let size = 0
  function emit(s: string | Uint8Array) {
    const bytes = typeof s === 'string' ? new TextEncoder().encode(s) : s
    chunks.push(new Uint8Array(bytes))
    size += bytes.length
  }
  function object(content: string, data?: Uint8Array) {
    offsets.push(size)
    emit(offsets.length + ' 0 obj\n' + content)
    if (data) {
      emit('\nstream\n')
      emit(data)
      emit('\nendstream')
    }
    emit('\nendobj\n')
  }
  emit('%PDF-1.4\n')
  object('<< /Type /Catalog /Pages 2 0 R >>')
  object(
    '<< /Type /Pages /Count ' +
      pages.length +
      ' /Kids [' +
      pages.map((_, i) => 3 + i * 3 + ' 0 R').join(' ') +
      '] >>',
  )
  pages.forEach((image, i) => {
    const n = 3 + i * 3
    object(
      '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Img ' +
        (n + 1) +
        ' 0 R >> >> /Contents ' +
        (n + 2) +
        ' 0 R >>',
    )
    object(
      '<< /Type /XObject /Subtype /Image /Width 1240 /Height 1754 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' +
        image.length +
        ' >>',
      image,
    )
    const command = new TextEncoder().encode('q 595 0 0 842 0 0 cm /Img Do Q')
    object('<< /Length ' + command.length + ' >>', command)
  })
  const xref = size
  emit('xref\n0 ' + (offsets.length + 1) + '\n0000000000 65535 f \n')
  for (const offset of offsets)
    emit(String(offset).padStart(10, '0') + ' 00000 n \n')
  emit(
    'trailer\n<< /Size ' +
      (offsets.length + 1) +
      ' /Root 1 0 R >>\nstartxref\n' +
      xref +
      '\n%%EOF',
  )
  download(new Blob(chunks, { type: 'application/pdf' }), 'citizen-report.pdf')
}
