import { useLocale } from '../app/locale'
import { Account, request } from '../app/auth'
import { readImage } from '../features/records'
import { Link, useNavigate } from 'react-router-dom'
import { useEffect, useState, useContext, type FormEvent } from 'react'
import { flushSync } from 'react-dom'
import { useSearchParams } from 'react-router-dom'
import { LockKeyhole, MapPin } from 'lucide-react'
import { Metadata } from '../components/Page'
import { PhotoPicker } from '../features/PhotoPicker'
import { Guidance } from '../features/Guidance'
import { ids, isIssue, issues } from '../features/issues'
import '../styles/report.css'

export function Component() {
  const { t } = useLocale()

  const { session } = useContext(Account)
  const [params] = useSearchParams()
  const initial = params.get('category') ?? ''
  const [generation, setGeneration] = useState(0)
  // Also reset after a browser back-forward cache round trip.
  useEffect(() => {
    const clear = () => flushSync(() => setGeneration((value) => value + 1))
    window.addEventListener('pagehide', clear)
    return () => window.removeEventListener('pagehide', clear)
  }, [])
  if (session === undefined) return <p role="status">{t('Loading…')}</p>
  return (
    <Draft
      key={(session?.user.id ?? 'public') + generation}
      initial={initial}
      citizen={session?.user.role === 'citizen'}
      clear={() => setGeneration((v) => v + 1)}
    />
  )
}

function Draft({
  initial,
  citizen,
  clear,
}: {
  initial: string
  citizen: boolean
  clear: () => void
}) {
  const { t } = useLocale()

  const [id] = useState(() => crypto.randomUUID())
  const [file, pick] = useState<File | null>(null)
  const [description, describe] = useState('')
  const [category, select] = useState<string>(isIssue(initial) ? initial : '')
  const [checking, check] = useState(false)
  const [busy, setBusy] = useState(false)
  const [gps, locate] = useState<GeolocationCoordinates>()
  const [waiting, wait] = useState(false)
  const [message, notify] = useState('')
  const navigate = useNavigate()
  function position() {
    if (gps) {
      locate(undefined)
      return
    }
    if (!navigator.geolocation)
      return notify('GPS unavailable. Enter the address manually.')
    wait(true)
    notify('')
    navigator.geolocation.getCurrentPosition(
      (p) => {
        locate(p.coords)
        wait(false)
      },
      () => {
        wait(false)
        notify(t('Location unavailable. Enter the address manually.'))
      },
      { timeout: 9000 },
    )
  }
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!citizen || busy || checking || waiting) return
    setBusy(true)
    notify('')
    const fields = Object.fromEntries(new FormData(e.currentTarget))
    const report = {
      ...fields,
      pin: fields.pin || null,
      ward: fields.ward || null,
      latitude: gps?.latitude,
      longitude: gps?.longitude,
    }
    try {
      await request('/reports', { id, report, image: await readImage(file) })
      navigate('/dashboard?case=' + id, { replace: true })
    } catch (error) {
      notify((error as Error).message)
      setBusy(false)
    }
  }
  return (
    <div className="wrap report">
      <Metadata
        title="Report an issue"
        description="Choose an optional photo and prepare a description and location on your device. Sign in to save a private report."
      />
      <p className="eyebrow">{t('Kolkata, West Bengal')}</p>
      <h1>{t('Report an issue')}</h1>
      <div className="local">
        <LockKeyhole size={18} />
        <p>
          <b>{t('Private draft.')}</b>{' '}
          {t(
            'Leaving clears your draft, including when you log in or register.',
          )}{' '}
          {citizen ? (
            t(
              'Submitting saves your report here. Nothing is sent to the municipality.',
            )
          ) : (
            <>
              {t('Use a citizen account to submit.')}{' '}
              <Link
                className="inline-flex items-center min-h-11 underline"
                to="/login"
              >
                {t('Login')}
              </Link>
            </>
          )}
        </p>
      </div>
      <form autoComplete="off" onSubmit={submit}>
        <fieldset disabled={busy} className="workspace min-w-0">
          <PhotoPicker change={pick} pending={check} />
          <section aria-labelledby="details-heading">
            <h2 id="details-heading">
              <span>02</span>
              {t('Describe and locate')}
            </h2>
            <label htmlFor="issue">{t('Issue category')}</label>
            <select
              id="issue"
              name="category"
              required
              value={category}
              onChange={e => select(e.target.value)}
              autoComplete="off"
            >
              <option value="">{t('Choose a category')}</option>
              {ids.map((id) => (
                <option key={id} value={id}>
                  {t(issues[id].name)}
                </option>
              ))}
            </select>
            <label htmlFor="description">{t('What did you notice?')}</label>
            <textarea
              id="description"
              value={description}
              onChange={e => describe(e.target.value)}
              name="description"
              required
              autoComplete="off"
              spellCheck={false}
              maxLength={3000}
              rows={4}
              placeholder={t('Describe the problem and how it affects people.')}
            />
            {citizen && !checking && <Guidance file={file} description={description} choose={value => {
              select(value)
              document.getElementById('issue')?.focus()
            }} />}
            <label htmlFor="location">
              <MapPin size={17} />
              {t('Location')}
            </label>
            <input
              id="location"
              name="locality"
              required
              autoComplete="off"
              spellCheck={false}
              maxLength={120}
              placeholder={t('Street, locality or nearby landmark')}
            />
            {citizen && (
              <>
                <label htmlFor="pin">{t('PIN code (optional)')}</label>
                <input
                  id="pin"
                  name="pin"
                  inputMode="numeric"
                  pattern="[1-9][0-9]{5}"
                  maxLength={6}
                />
                <label htmlFor="ward">{t('Ward (optional)')}</label>
                <select id="ward" name="ward">
                  <option value="">{t('Unknown')}</option>
                  {Array.from({ length: 144 }, (_, i) => (
                    <option key={i}>{i + 1}</option>
                  ))}
                </select>
                <p className="tip">
                  {t('Self-reported ward. Historical boundaries omit 142–144.')}
                </p>
                <button
                  type="button"
                  className="secondary my-3"
                  disabled={waiting}
                  onClick={position}
                >
                  {gps
                    ? t('Remove GPS')
                    : waiting
                      ? t('Locating…')
                      : t('Use current location')}
                </button>
                {gps && (
                  <p>
                    GPS included · {gps.latitude.toFixed(5)},{' '}
                    {gps.longitude.toFixed(5)}
                  </p>
                )}
                {message && <p role="alert">{t(message)}</p>}
                <button
                  className="primary w-full"
                  disabled={waiting || checking || busy}
                >
                  {busy ? t('Saving…') : t('Submit report')}
                </button>
              </>
            )}
            <button
              type="button"
              className="secondary clear"
              onClick={() => {
                if (confirm(t('Clear the photo and all draft details?')))
                  clear()
              }}
            >
              {t('Clear draft')}
            </button>
          </section>
        </fieldset>
      </form>
    </div>
  )
}
