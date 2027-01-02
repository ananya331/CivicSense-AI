import { useLocale } from '../app/locale'
import { ArrowUpRight } from 'lucide-react'
import { repository } from '../app/navigation'
import { Next, Page } from '../components/Page'
export function Component() {
  const { t } = useLocale()
  return (
    <Page
      title="Contact"
      description="Share public project feedback safely and find the right channel for municipal issues."
    >
      <div className="split">
        <div>
          <p className="eyebrow">{t('Contact')} </p>
          <h1>{t('Talk to the project team')} </h1>
          <p className="lead">
            {t(
              'Found an accessibility issue, an unclear instruction or a broken page?',
            )}{' '}
          </p>
          <a className="primary mt-6" href={repository + '/issues'}>
            {t('Project issues on GitHub')} <ArrowUpRight size={18} />
          </a>
        </div>
        <div className="story">
          <section>
            <h2>{t('Keep feedback public-safe')} </h2>
            <p>
              {t(
                'Include the page name, browser, screen size and steps to reproduce the problem. GitHub posts are public. Leave out addresses, photos, credentials and security vulnerabilities.',
              )}{' '}
            </p>
          </section>
          <section>
            <h2>{t('Reporting a street problem?')} </h2>
            <p>
              {t(
                'GitHub is for website feedback. This independent project does not dispatch repairs or forward complaints. Use your municipality’s official channel for action.',
              )}{' '}
            </p>
            <Next to="/help">{t('Visit the help centre')} </Next>
          </section>
        </div>
      </div>
    </Page>
  )
}
