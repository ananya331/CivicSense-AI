import { useRef, useState } from 'react'
import { useLocale } from '../app/locale'

export function Mask({ url, apply, discard }: {
  url: string
  apply: (file: File) => void
  discard: () => void
}) {
  const { t } = useLocale()
  const image = useRef<HTMLImageElement>(null)
  const [tiles, select] = useState<number[]>([])
  const [busy, wait] = useState(false)
  const [failed, fail] = useState(false)
  async function save() {
    wait(true)
    try {
      const source = image.current!
      await source.decode()
      const canvas = document.createElement('canvas')
      const scale = Math.min(1, 1600 / Math.max(source.naturalWidth, source.naturalHeight))
      canvas.width = Math.max(1, Math.round(source.naturalWidth * scale))
      canvas.height = Math.max(1, Math.round(source.naturalHeight * scale))
      const context = canvas.getContext('2d')!
      context.drawImage(source, 0, 0, canvas.width, canvas.height)
      context.fillStyle = '#000'
      const w = canvas.width / 5
      const h = canvas.height / 5
      for (const tile of tiles) {
        context.fillRect(Math.floor(tile % 5 * w), Math.floor(Math.floor(tile / 5) * h),
          Math.ceil(w) + 1, Math.ceil(h) + 1)
      }
      const blob = await new Promise<Blob | null>((done) => canvas.toBlob(done, 'image/jpeg', .9))
      if (!blob) throw new Error()
      if (image.current === source) apply(new File([blob], 'redacted.jpg', { type: blob.type }))
    } catch {
      fail(true)
      wait(false)
    }
  }
  return <fieldset className="mask-editor" disabled={busy}>
    <legend>{t('Cover faces and plates')}</legend>
    <p>{t('Select squares to cover. Check the result before sharing.')}</p>
    <div className="mask-grid">
      <img ref={image} src={url} alt={t('Selected photo')} />
      <div>
        {Array.from({length: 25}, (_, i) => (
          <button key={i} type="button" aria-label={t('Square') + ' ' + (i+1)}
            aria-pressed={tiles.includes(i)}
            onClick={() => select(old => old.includes(i) ? old.filter(k => k !== i) : [...old, i])} />
        ))}
      </div>
    </div>
    {failed && <p role="alert">{t('Could not cover photo. Remove it and try again.')}</p>}
    <div className="picker-actions">
      <button type="button" className="primary" disabled={!tiles.length} onClick={save}>{t('Apply cover')}</button>
      <button type="button" className="secondary" onClick={discard}>{t('Remove')}</button>
    </div>
  </fieldset>
}
