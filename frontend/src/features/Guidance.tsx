import { useEffect, useState } from 'react'
import { request } from '../app/auth'
import { useLocale } from '../app/locale'
import { readImage } from './records'
import { isIssue, issues, type IssueId } from './issues'

type Advice = { category: IssueId; explanation: string; limitations: string; version: string }

export function Guidance({file, description, choose}: {
  file: File | null; description: string; choose: (value:IssueId) => void
}) {
  const {lang,t} = useLocale()
  const [enabled,enable] = useState(false)
  const [busy,wait] = useState(false)
  const [response,save] = useState<{file:File|null;description:string;lang:string;answer:Advice|null}>()
  const answer = response && response.file === file && response.description === description && response.lang === lang
    ? response.answer : undefined
  const show = (answer:Advice|null) => save({file,description,lang,answer})
  useEffect(() => {
    let active = true
    request<{available:boolean}>('/reports/suggestion')
      .then(data => { if (active) enable(data.available) })
      .catch(() => { if (active) enable(false) })
    return () => {active=false}
  }, [])
  async function ask() {
    wait(true)
    try {
      const data = await request<Advice | null>('/reports/suggestion',
        {description, language:lang, image:await readImage(file)})
      show(data && isIssue(data.category) ? data : null)
    } catch {show(null)}
    finally {wait(false)}
  }
  if (!enabled) return <p className="tip">{t('Choose manually. AI suggestions aren’t available yet.')}</p>
  return <div aria-live="polite">
    <p className="tip">{t('Use the description and photo for a suggestion without saving this draft.')}</p>
    <button type="button" className="secondary" onClick={ask} disabled={busy || (!file && !description.trim())}>
      {t(busy ? 'Loading…' : 'Suggest a category')}
    </button>
    {answer === null && <p>{t('No suggestion. Choose a category manually.')}</p>}
    {answer && <>
      <p><strong>{t(issues[answer.category].name)}</strong> · {t('Suggestion only')}</p>
      <p>{answer.explanation}</p><p>{answer.limitations}</p>
      <button type="button" className="secondary" onClick={() => choose(answer.category)}>{t('Use this category')}</button>
    </>}
  </div>
}
