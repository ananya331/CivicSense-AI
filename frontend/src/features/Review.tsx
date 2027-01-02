import { useLocale } from '../app/locale'
import { useEffect, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { request } from '../app/auth'
import { type Case, date, download } from './records'

type Summary = {
  reports: number
  links: number
  recurring: { lat: number; lon: number; category: string; months: number }[]
  trends: { month: string; category: string; count: number }[]
  cells: { lat: number; lon: number; count: number; group: number | null }[]
}
type Event = {
  id: number
  actor_id: string | null
  action: string
  created_at: string
  complaint_id: string | null
}
type Matches = {
  candidates: Case[]
  linked: string | null
  reason: string | null
}
export function Analytics() {
  const { t } = useLocale()

  const [summary, set] = useState<Summary>()
  const [audit, log] = useState<Event[]>([])
  const [offset, page] = useState(0)
  const [error, fail] = useState('')
  useEffect(() => {
    let active = true
    Promise.all([
      request<Summary>('/admin/summary', {}),
      request<Event[]>('/admin/audit?limit=10&offset=' + offset),
    ])
      .then(([s, a]) => {
        if (active) {
          set(s)
          log(a)
        }
      })
      .catch((e) => {
        if (active) fail(e.message)
      })
    return () => {
      active = false
    }
  }, [offset])
  async function report() {
    try {
      const data = await request<Summary>('/admin/summary?export=true', {})
      const safe = (s: string) => (/^[a-z_]+$/.test(s) ? s : 'other')
      const rows = [
        'Month (IST),Category,Reports',
        ...data.trends.map((t) =>
          [t.month, safe(t.category), t.count].join(','),
        ),
      ]
      download(
        new Blob([rows.join('\r\n')], { type: 'text/csv' }),
        'platform-trends.csv',
      )
    } catch (e) {
      fail((e as Error).message)
    }
  }
  return (
    <>
      {error && <p role="alert">{t(error)}</p>}
      {summary && (
        <>
          <div className="local">
            {summary.reports} {t('reports')} · {summary.links}{' '}
            {t('confirmed links')} · {summary.reports - summary.links}{' '}
            {t('groups including unreviewed reports')}
          </div>
          <details>
            <summary>{t('Analytics & area map')}</summary>
            <div className="case-grid">
              <section>
                <h2>{t('Category trends')}</h2>
                <p>
                  {t(
                    'Monthly submissions in IST, including linked reports. At least five reporters required.',
                  )}
                </p>
                {summary.trends.length ? (
                  summary.trends.map((trend) => (
                    <div
                      key={trend.month + trend.category}
                      className="desk-row"
                    >
                      <span>
                        {trend.month} · {t(trend.category.replaceAll('_', ' '))}
                      </span>
                      <strong>{trend.count}</strong>
                    </div>
                  ))
                ) : (
                  <p>{t('Insufficient records')}</p>
                )}
                <button className="secondary" onClick={report}>
                  {t('Download trends CSV')}
                </button>
              </section>
              <section>
                <h2>{t('Kolkata · reporting grid')}</h2>
                <p>
                  {t(
                    'North ↑ · 22.40–22.75° N, 88.20–88.55° E. Only cells with at least five different reporters are shown. Blank cells include suppressed records.',
                  )}
                </p>
                {summary.cells.length > 0 && <div className="geo-grid" aria-hidden>
                  {Array.from({ length: 49 }, (_, i) => {
                    const cell = summary.cells.find(
                      (c) =>
                        Math.round(c.lat * 20) === 454 - Math.floor(i / 7) &&
                        Math.round(c.lon * 20) === 1764 + (i % 7),
                    )
                    return (
                      <span key={i} className={cell ? 'mapped' : ''}>
                        {cell?.count}
                      </span>
                    )
                  })}
                </div>}
                {summary.cells.some((c) => c.group) && <p>{t('Groups join adjacent visible cells. They do not confirm a shared cause.')}</p>}
              {summary.cells.map((c) => (
                  <p key={c.lat + ',' + c.lon}>
                    {c.lat}–{(c.lat + 0.05).toFixed(2)}° N · {c.lon}–
                  {(c.lon + 0.05).toFixed(2)}° E · {c.count}
                  {c.group && ' · ' + t('Group') + ' ' + c.group}
                  </p>
                ))}
                {!summary.cells.length && <p>{t('Insufficient records')}</p>}
                <h3>{t('Repeated reporting areas')}</h3>
                <p>{t('Review areas with more qualifying months first. Each month needs five reporters for the same category. Linked duplicates are excluded. This does not establish severity.')}</p>
                {summary.recurring.length === 0 ? <p>{t('Insufficient records')}</p> :
                  <ol>{summary.recurring.map(row => (
                    <li key={row.lat + ',' + row.lon + row.category}>
                      <strong>{t(row.category.replaceAll('_', ' '))}</strong> · {row.months} {t('months')}
                      <br />{row.lat}–{(row.lat + 0.05).toFixed(2)}° N · {row.lon}–{(row.lon + 0.05).toFixed(2)}° E
                    </li>
                  ))}</ol>}
              </section>
            </div>
          </details>
          <details>
            <summary>{t('Audit history')}</summary>
            {audit.map((a) => (
              <article key={a.id}>
                <b>{a.action}</b> · {date(a.created_at)}
                <p>
                  {t('Actor')} · {a.actor_id ?? '—'}
                </p>
                {a.complaint_id && (
                  <Link to={'?case=' + a.complaint_id}>
                    CS-{a.complaint_id}
                  </Link>
                )}
              </article>
            ))}
            <div className="desk-row">
              {offset > 0 && (
                <button className="secondary" onClick={() => page(offset - 10)}>
                  {t('Newer')}
                </button>
              )}
              {audit.length === 10 && (
                <button className="secondary" onClick={() => page(offset + 10)}>
                  {t('Older')}
                </button>
              )}
            </div>
          </details>
        </>
      )}
    </>
  )
}
export function Review({ item, reload }: { item: Case; reload: () => void }) {
  const { t } = useLocale()

  const path = '/admin/matches/' + item.id
  const [matches, set] = useState<Matches>()
  const [error, fail] = useState('')
  const [busy, wait] = useState(false)
  useEffect(() => {
    request<Matches>(path)
      .then(set)
      .catch((e) => fail(e.message))
  }, [path])
  async function change(endpoint: string, data: object, method = 'POST') {
    wait(true)
    try {
      await request(endpoint, data, method)
      reload()
    } catch (e) {
      fail((e as Error).message)
      wait(false)
    }
  }
  function status(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const data = new FormData(e.currentTarget)
    void change(
      '/complaints/' + item.id + '/status',
      { status: data.get('status'), note: data.get('note') || null },
      'PATCH',
    )
  }
  return (
    <fieldset disabled={busy}>
      {['submitted', 'in_review'].includes(item.status) && (
        <form onSubmit={status}>
          <label>
            {t('New platform status')}
            <select name="status">
              {item.status === 'submitted' ? (
                <option value="in_review">{t('In review')}</option>
              ) : (
                <option value="resolved">{t('Resolved')}</option>
              )}
              <option value="rejected">{t('Rejected')}</option>
            </select>
          </label>
          <label>
            {t('Note for citizen (required for rejection)')}
            <textarea name="note" maxLength={500} />
          </label>
          <button className="primary">{t('Update status')}</button>
        </form>
      )}
      {error && <p role="alert">{t(error)}</p>}
      <h2>{t('Potential duplicates')}</h2>
      {matches?.linked ? (
        <>
          <Link to={'?case=' + matches.linked}>
            {t('Linked to')} CS-{matches.linked}
          </Link>
          <p>{matches.reason}</p>
          <button
            className="secondary"
            onClick={() => change(path + '/undo', {})}
          >
            {t('Undo link')}
          </button>
        </>
      ) : (
        <>
          <p>
            {t(
              'Same category and locality or ward within 30 days. Ranked by wording. Compare evidence before linking.',
            )}
          </p>
          {matches?.candidates.map((c) => (
            <article key={c.id}>
              <Link
                className="underline inline-flex min-h-11"
                to={'?case=' + c.id}
              >
                CS-{c.id}
              </Link>
              <p>
                {date(c.created_at)} · {c.locality}
              </p>
              <p>{c.description}</p>
              <form
                onSubmit={(e) => {
                  e.preventDefault()
                  if (
                    confirm(
                      t('Link this report to the selected primary report?'),
                    )
                  )
                    void change(path, {
                      target: c.id,
                      reason: new FormData(e.currentTarget).get('reason'),
                    })
                }}
              >
                <label>
                  {t('Review reason')}
                  <input name="reason" required maxLength={300} />
                </label>
                <button className="secondary">{t('Confirm link')}</button>
              </form>
            </article>
          ))}
          {matches && !matches.candidates.length && (
            <p>{t('No matching candidates')}</p>
          )}
        </>
      )}
    </fieldset>
  )
}
