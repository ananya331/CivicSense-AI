import { useLocale } from '../app/locale'
import { useState, useRef, useEffect, type ChangeEvent } from 'react'
import {
  Camera,
  ImagePlus,
  Images,
  Trash2,
  RefreshCw,
  CircleAlert,
} from 'lucide-react'
import { validatePhoto, decodePhoto } from './photo'
import { Mask } from './Mask'

interface Preview {
  file: File
  url: string
}
export function PhotoPicker({
  change,
  pending,
}: {
  change?: (f: File | null) => void
  pending?: (value: boolean) => void
} = {}) {
  const { t } = useLocale()

  const [photo, setPhoto] = useState<Preview | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [masking, mask] = useState(false)
  const [drag, setDrag] = useState(false)
  const gallery = useRef<HTMLInputElement>(null)
  const camera = useRef<HTMLInputElement>(null)
  const sequence = useRef(0)
  const urls = useRef(new Set<string>())

  function release(url: string) {
    if (urls.current.delete(url)) URL.revokeObjectURL(url)
  }
  useEffect(() => {
    const active = urls.current
    return () => {
      sequence.current++
      active.forEach((url) => URL.revokeObjectURL(url))
      active.clear()
    }
  }, [])
  function remove() {
    mask(false)
    sequence.current++
    if (photo) release(photo.url)
    setPhoto(null)
    change?.(null)
    pending?.(false)
    setError('')
    setBusy(false)
  }
  async function choose(files: File[]) {
    if (!files.length) return
    const id = ++sequence.current
    setError('')
    setBusy(true)
    pending?.(true)
    let candidate = ''
    try {
      const file = files[0]
      if (!file || files.length !== 1)
        throw new Error('Choose one photo at a time.')
      await validatePhoto(file)
      if (sequence.current !== id) return
      candidate = URL.createObjectURL(file)
      urls.current.add(candidate)
      await decodePhoto(candidate)
      if (sequence.current !== id) return
      if (photo) release(photo.url)
      setPhoto({ file, url: candidate })
      change?.(file)
      candidate = ''
    } catch (reason) {
      if (sequence.current === id)
        setError(
          reason instanceof Error
            ? reason.message
            : 'Could not open the file. Please try again.',
        )
    } finally {
      if (candidate) release(candidate)
      if (sequence.current === id) {
        setBusy(false)
        pending?.(false)
      }
    }
  }
  function picked(event: ChangeEvent<HTMLInputElement>) {
    const files = Array.from(event.target.files ?? [])
    event.target.value = ''
    void choose(files)
  }
  if (photo && masking) return <Mask url={photo.url} discard={remove} apply={file => {
    remove()
    void choose([file])
  }} />
  return (
    <section aria-labelledby="photo-heading">
      <h2 id="photo-heading">
        <span>01</span>
        {t('Add a photo')}
        <small>{t('Optional')}</small>
      </h2>
      <input
        hidden
        ref={gallery}
        type="file"
        accept="image/jpeg,image/png"
        aria-label="Photo library"
        onChange={picked}
      />
      <input
        hidden
        ref={camera}
        type="file"
        accept="image/jpeg,image/png"
        capture="environment"
        aria-label="Camera photo"
        onChange={picked}
      />
      <div
        className={'drop ' + (drag ? 'dragging' : '')}
        onDragOver={(e) => {
          e.preventDefault()
          setDrag(true)
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault()
          setDrag(false)
          void choose(Array.from(e.dataTransfer.files))
        }}
      >
        {photo ? (
          <>
            <img
              className="preview"
              src={photo.url}
              alt="Selected issue preview"
            />
            <p>{photo.file.name}</p>
            <button type="button" className="secondary" disabled={busy} onClick={() => {
              change?.(null)
              pending?.(true)
              mask(true)
            }}>{t('Cover faces and plates')}</button>
          </>
        ) : (
          <>
            <ImagePlus size={42} strokeWidth={1.6} />
            <strong>{t('Choose a photo of the issue')}</strong>
            <p className="desktop-tip">
              {t('Drag and drop it here or browse your files.')}
            </p>
          </>
        )}
        <div className="picker-actions">
          <button
            type="button"
            className={photo ? 'secondary' : 'primary'}
            onClick={() => gallery.current?.click()}
          >
            {photo ? (
              <>
                <RefreshCw size={17} />
                {t('Replace')}
              </>
            ) : (
              <>
                <Images size={18} />
                <span className="desktop-tip">{t('Browse files')}</span>
                <span className="touch-tip">{t('Gallery')}</span>
              </>
            )}
          </button>
          <button
            type="button"
            className="secondary camera"
            onClick={() => camera.current?.click()}
          >
            <Camera size={18} />
            {t('Take photo')}
          </button>
          {photo && (
            <button type="button" className="remove" onClick={remove}>
              <Trash2 size={17} />
              {t('Remove')}
            </button>
          )}
        </div>
        <p className="limits">
          {t('One JPEG or PNG · Up to 4 MiB and 8 million pixels')}
        </p>
      </div>
      {busy && <div role="status">{t('Checking photo…')}</div>}
      {error && (
        <div className="error" role="alert">
          <CircleAlert size={19} />
          <span>
            {t(error)} {photo ? 'Your previous photo is still selected.' : ''}
          </span>
        </div>
      )}
      <p className="tip">
        {t(
          'Avoid faces, number plates and private details. You can continue without a photo.',
        )}
      </p>
    </section>
  )
}
