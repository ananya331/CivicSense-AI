import { useLocale } from '../app/locale'
import { Page, Next } from '../components/Page'
export function Component() {
  const { t } = useLocale()

  return (
    <Page
      title="How it works"
      description="Learn what to include in a civic report and what independent review statuses mean."
    >
      <p className="eyebrow">{t('Resident guide')} </p>
      <h1>{t('How it works')}</h1>
      <div className="atlas">
        <ol className="process">
          {[
            [
              t('Photograph the problem'),
              'Choose a photo or take one from a safe spot. If you prefer, skip the photo and use a written description.',
            ],
            [
              t('Describe and locate it'),
              'Choose a category and explain the impact. Enter a locality and a nearby landmark by hand.',
            ],
            [
              t('Submit the report'),
              'Sign in before drafting. Submit to CivicSense AI after checking your details.',
            ],
            [
              t('Track progress'),
              'You will be able to follow the review and see its outcome. A status change here does not confirm a municipal repair.',
            ],
          ].map(([title = '', text = ''], i) => (
            <li key={t(title)}>
              <span>0{i + 1}</span>
              <div>
                <h2>{t(title)}</h2>
                <p>{t(text)}</p>
              </div>
            </li>
          ))}
        </ol>
        <aside className="paper">
          <h2>{t('Available today')} </h2>
          <p>
            {t(
              'Use a local citizen account to submit and track test reports.',
            )}{' '}
          </p>
          <Next to="/report">{t('Prepare a report')}</Next>
          <Next to="/guide">{t('Open reporting guide')} </Next>
          <p>
            {t(
              'For municipal action, contact the responsible authority directly.',
            )}{' '}
          </p>
        </aside>
      </div>
    </Page>
  )
}
