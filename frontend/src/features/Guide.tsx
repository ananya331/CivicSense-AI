import { useLocale } from '../app/locale'
import { useEffect, useRef } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { X } from 'lucide-react'
import { ids, isIssue, issues } from './issues'
import { Home } from '../pages/Home'
import { Metadata, NotFound } from '../components/Page'

export function GuidePage() {
  const { category } = useParams()
  if (category && !isIssue(category)) return <NotFound />
  const label = isIssue(category) ? issues[category].name : 'General'
  return (
    <>
      <Home guide />
      <Metadata
        title={label + ' preparation checklist'}
        description={
          'Prepare a report using the ' +
          label.toLowerCase() +
          ' checklist without submitting any information.'
        }
      />
      <Guide />
    </>
  )
}

function Guide() {
  const { t } = useLocale()

  const { category } = useParams()
  const navigate = useNavigate()
  const dialog = useRef<HTMLDialogElement>(null)
  const selection = isIssue(category) ? category : ''
  useEffect(() => {
    const node = dialog.current!
    node.showModal()
    return () => node.close()
  }, [])
  function close() {
    navigate('/', { replace: true })
  }
  return (
    <dialog ref={dialog} aria-labelledby="guide-title" onCancel={close}>
      <div className="flex items-center justify-between">
        <span className="eyebrow">{t('Reporting guide')}</span>
        <button
          type="button"
          className="square"
          aria-label="Close guide"
          onClick={close}
        >
          <X />
        </button>
      </div>
      <h2 id="guide-title">{t('Prepare a report')}</h2>
      <p>
        Use this guide to plan. Sign in before preparing a report to submit.
      </p>
      <label htmlFor="category">{t('What did you notice?')}</label>
      <select
        id="category"
        value={selection}
        onChange={(event) =>
          navigate('/guide/' + event.target.value, { replace: true })
        }
      >
        <option value="">{t('Choose a category')}</option>
        {ids.map((id) => (
          <option key={id} value={id}>
            {t(issues[id].name)}
          </option>
        ))}
      </select>
      <p className="advice" aria-live="polite">
        {selection
          ? t(issues[selection].hint)
          : t('Pick an issue to see what details to include.')}
      </p>
      <p>
        {t(
          'Note the locality and a public landmark. If it’s safe to take a photo, keep faces, number plates and personal details out of frame.',
        )}
      </p>
      <button className="primary mt-6" onClick={close}>
        {t('Back to overview')}
      </button>
    </dialog>
  )
}
