import { useLocale } from '../app/locale'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Review, Analytics } from './Review'
import { ids } from './issues'
import { Metadata } from '../components/Page'
import { request } from '../app/auth'
import { PhotoPicker } from './PhotoPicker'
import {
  date,
  readImage,
  type Case,
  type Evidence,
  type History,
} from './records'
import { savePdf } from './pdf'
import { createPortal } from 'react-dom'
import '../styles/report.css'
import '../styles/desk.css'

const states = ['submitted', 'in_review', 'resolved', 'rejected']
export const label = (s: string) => s.replaceAll('_', ' ')
type List = { items: Case[]; total: number }
export function Desk({ admin }: { admin: boolean }) {
  const { t } = useLocale()

  const [params] = useSearchParams()
  const key = params.get('case')
  const [version, refresh] = useState(0)
  return (
    <div className="wrap desk report">
      <Metadata
        title={admin ? 'Administration' : t('My reports')}
        description="Private platform records"
      />
      <p className="eyebrow">
        {admin ? t('Platform administrator') : t('Citizen account')}
      </p>
      <div className="desk-row">
        <h1>
          {key
            ? t('Report details')
            : admin
              ? t('Infrastructure review')
              : t('My reports')}
        </h1>
        {(!admin || key) && (
          <Link
            className="secondary"
            to={key ? (admin ? '/admin' : '/dashboard') : '/report'}
          >
            {key ? t('Back to list') : t('Report an Issue')}
          </Link>
        )}
      </div>
      {admin && !key && <Analytics />}
      {key ? (
        <Detail
          key={key + version}
          id={key}
          admin={admin}
          reload={() => refresh((v) => v + 1)}
        />
      ) : (
        <Queue />
      )}
    </div>
  )
}

function Queue() {
  const { t } = useLocale()

  const [list, set] = useState<List>()
  const [error, fail] = useState('')
  const [status, filter] = useState('')
  const [filters, apply] = useState('')
  const [offset, page] = useState(0)
  const [attempt, retry] = useState(0)
  useEffect(() => {
    let active = true
    set(undefined)
    fail('')
    request<List>(
      '/complaints?limit=10&offset=' +
        offset +
        filters +
        (status ? '&status=' + status : ''),
    )
      .then((v) => {
        if (active) set(v)
      })
      .catch((e) => {
        if (active) fail(e.message)
      })
    return () => {
      active = false
    }
  }, [offset, status, filters, attempt])
  return (
    <>
      <form
        className="desk-row"
        onSubmit={(e) => {
          e.preventDefault()
          page(0)
          const data = new FormData(e.currentTarget)
          const query = new URLSearchParams()
          for (const [k, v] of data) if (v) query.set(k, String(v))
          apply('&' + query.toString())
        }}
      >
        <label>
          {t('Search reports')}
          <input
            className="search-field"
            name="q"
            maxLength={100}
            placeholder={t('Reference or locality')}
          />
        </label>
        <label>
          {t('Category')}
          <select name="category">
            <option value="">{t('All categories')}</option>
            {ids.map((s) => (
              <option key={s} value={s}>
                {t(label(s))}
              </option>
            ))}
          </select>
        </label>
        <label>
          {t('Ward')}
          <input name="ward" maxLength={32} inputMode="numeric" />
        </label>
        <button className="secondary">{t('Apply filters')}</button>
      </form>
      <div className="desk-row">
        <label>
          {t('Filter by status')}
          <select
            value={status}
            onChange={(e) => {
              filter(e.target.value)
              page(0)
            }}
          >
            <option value="">{t('All statuses')}</option>
            {states.map((s) => (
              <option key={s} value={s}>
                {t(label(s))}
              </option>
            ))}
          </select>
        </label>
        {list && (
          <strong>
            {list.total} {t('reports')}
          </strong>
        )}
      </div>
      {error ? (
        <div role="alert">
          <p>{t(error)}</p>
          <button className="secondary" onClick={() => retry(attempt + 1)}>{t('Try again')}</button>
        </div>
      ) : !list ? (
        <p role="status">{t('Loading…')}</p>
      ) : (
        <>
          {!list.total && (
            <p className="local">{t('No reports match this view.')}</p>
          )}
          {list.items.map((item) => (
            <Link key={item.id} className="case-line" to={'?case=' + item.id}>
              <strong>{t(label(item.category))}</strong>
              <span>{item.locality}</span>
              <time>{date(item.created_at)}</time>
              <b>{t(label(item.status))} →</b>
              <small>CS-{item.id}</small>
            </Link>
          ))}
          <div className="desk-row">
            {offset > 0 && (
              <button className="secondary" onClick={() => page(offset - 10)}>
                {t('Previous')}
              </button>
            )}
            {offset + 10 < list.total && (
              <button className="secondary" onClick={() => page(offset + 10)}>
                {t('Next')}
              </button>
            )}
          </div>
        </>
      )}
    </>
  )
}

function Detail({
  id,
  admin,
  reload,
}: {
  id: string
  admin: boolean
  reload: () => void
}) {
  const { t } = useLocale()

  const [record, set] = useState<[Case, History[], Evidence]>()
  const [error, fail] = useState('')
  const path = '/complaints/' + encodeURIComponent(id)
  useEffect(() => {
    if (!/^[a-f0-9-]{36}$/i.test(id)) {
      fail('Invalid reference')
      return
    }
    let active = true
    Promise.all([
      request<Case>(path),
      request<History[]>(path + '/history'),
      request<Evidence>(path + '/observations'),
    ])
      .then((v) => {
        if (active) set(v)
      })
      .catch((e) => {
        if (active) fail(e.message)
      })
    return () => {
      active = false
    }
  }, [path, id])
  if (error) return <p role="alert">{t(error)}</p>
  if (!record) return <p role="status">{t('Loading…')}</p>
  const [item, history, evidence] = record
  return (
    <>
      <p className="local">CS-{item.id}</p>
      <div className="case-grid">
        <section>
          <h2>{t(label(item.category))}</h2>
          <p>{item.description}</p>
          <p>
            {[
              item.locality,
              item.city,
              item.pin,
              item.ward && 'Ward ' + item.ward,
            ]
              .filter(Boolean)
              .join(' · ')}
          </p>
          <h2>{t('Platform timeline')}</h2>
          {history.map((h) => (
            <article key={h.status}>
              <strong>{t(label(h.status))}</strong>
              <p>{date(h.created_at)}</p>
              {h.note}
            </article>
          ))}
          <p className="tip">
            {t(
              'Platform status does not establish municipal action or repair.',
            )}
          </p>
          {admin ? (
            <Review item={item} reload={reload} />
          ) : (
            <Official item={item} />
          )}
        </section>
        <section>
          <h2>{t('Evidence & follow-ups')}</h2>
          <div className="comparison">
          {evidence.photo && (
            <figure>
              <img alt="Original report" src={'/api' + path + '/photo'} />
              <figcaption>
                {t('Original')} · {date(item.created_at)}
              </figcaption>
            </figure>
          )}
          {evidence.observations.map((o) => (
            <article key={o.id}>
              <b>
                {t('Citizen update')} · {date(o.created_at)}
              </b>
              <p>{o.note}</p>
              {o.reference && (
                <p>
                  {t('Municipal reference (unverified)')} · {o.reference}
                </p>
              )}
              {o.photo && (
                <img
                  loading="lazy"
                  alt="Follow-up observation"
                  src={'/api' + path + '/observations/' + o.id + '/photo'}
                />
              )}
            </article>
          ))}
          </div>
          {!admin && <Follow path={path} reload={reload} />}
        </section>
      </div>
    </>
  )
}

function Follow({ path, reload }: { path: string; reload: () => void }) {
  const { t } = useLocale()

  const [file, pick] = useState<File | null>(null)
  const [busy, wait] = useState(false)
  const [checking, check] = useState(false)
  const [error, fail] = useState('')
  const [id] = useState(() => crypto.randomUUID())
  async function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const data = new FormData(e.currentTarget)
    wait(true)
    try {
      await request(path + '/observations', {
        id,
        note: data.get('note'),
        reference: data.get('reference') || null,
        image: await readImage(file),
      })
      reload()
    } catch (e) {
      fail((e as Error).message)
      wait(false)
    }
  }
  return (
    <form autoComplete="off" onSubmit={save}>
      <fieldset disabled={busy}>
        <h2>{t('New observation')}</h2>
        <label>
          {t('Follow-up note')}
          <textarea name="note" required maxLength={1000} />
        </label>
        <label>
          {t('Municipal reference (optional)')}
          <input name="reference" maxLength={100} />
        </label>
        <PhotoPicker change={pick} pending={check} />
        {error && <p role="alert">{t(error)}</p>}
        <button className="primary" disabled={checking || busy}>
          {busy ? t('Saving…') : t('Save follow-up')}
        </button>
      </fieldset>
    </form>
  )
}

function Official({ item }: { item: Case }) {
  const { t } = useLocale()

  const [subject, title] = useState(
    t('Request for inspection') + ' · ' + t(label(item.category)),
  )
  const [body, edit] = useState(
    [
      t('Dear Grievance Officer,'),
      '',
      t('Please inspect the following issue in') + ' ' + item.city + '.',
      t('Reported on') + ' ' + date(item.created_at),
      '',
      item.description,
      '',
      t('Location') + ': ' + item.locality,
      '',
      t('Please share a complaint reference for follow-up.'),
      t('Thank you.'),
    ].join('\n'),
  )
  const [message, notify] = useState('')
  return (
    <details>
      <summary>{t('Prepare an official complaint')}</summary>
      <p>
        {t(
          'Review and remove personal details before sharing. Downloads and clipboard contents can remain on this device. Nothing is sent automatically.',
        )}
      </p>
      <label>
        {t('Email subject')}
        <input
          autoComplete="off"
          value={subject}
          maxLength={160}
          onChange={(e) => title(e.target.value)}
        />
      </label>
      <label>
        {t('Editable draft')}
        <textarea
          autoComplete="off"
          rows={9}
          value={body}
          maxLength={4500}
          onChange={(e) => edit(e.target.value)}
        />
      </label>
      <div className="desk-row draft-actions">
        <button
          className="secondary"
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(subject + '\n\n' + body)
              notify('Copied')
            } catch {
              notify('Select the text and copy manually.')
            }
          }}
        >
          {t('Copy draft')}
        </button>
        <button
          className="primary"
          disabled={!body.trim()}
          onClick={() => savePdf(subject, body)}
        >
          {t('Download PDF')}
        </button>
        <button className="secondary" disabled={!body.trim()} onClick={() => window.print()}>
          {t('Print or save text PDF')}
        </button>
        {createPortal(
          <article className="print-draft">
            <strong>CivicSense AI · {t('Editable draft')}</strong>
            <h1 dir="auto">{subject}</h1>
            <div dir="auto">{body}</div>
          </article>,
          document.body,
        )}
      </div>
      <p role="status">{t(message)}</p>
      {item.city === 'Kolkata' && (
        <>
          <a
            href="https://www.kmcgov.in/KMCPortal/jsp/ComplaintProcedure.jsp"
            target="_blank"
            rel="noreferrer"
          >
            {t('KMC complaint procedure ↗')}
          </a>
          <a
            href="https://www.kmcgov.in/KMCPortal/jsp/ComplaintSearch.jsp"
            target="_blank"
            rel="noreferrer"
          >
            {t('KMC grievance search ↗')}
          </a>
        </>
      )}
    </details>
  )
}
