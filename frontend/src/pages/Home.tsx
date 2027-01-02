import { useLocale } from '../app/locale'
import { Link } from 'react-router-dom'
import { Camera, MapPin } from 'lucide-react'
import city from '../assets/kolkata-1320.webp'
import smallCity from '../assets/kolkata-720.webp'
import { Metadata, Next } from '../components/Page'
import { IssueLinks } from '../features/IssueLinks'

export function Home({ guide = false }: { guide?: boolean }) {
  const { t } = useLocale()

  return (
    <>
      {!guide && (
        <Metadata
          title="Civic reporting in Kolkata"
          description="Prepare clear reports about Kolkata roads, streetlights, drainage and waste with an independent civic reporting guide."
        />
      )}
      <section className="hero">
        <div className="wrap intro">
          <div>
            <p className="eyebrow flex items-center gap-2">
              <MapPin size={17} />
              {t('Kolkata, West Bengal')}
            </p>
            <h1>
              {t('Start with')}
              <span className="block">{t('a photo.')}</span>
            </h1>
            <p className="lead">
              {t(
                'From potholes to blocked drains, show what you saw in Kolkata. Add a photo if it’s safe, describe the problem and tell us where it is.',
              )}
            </p>
            <div className="actions flex flex-wrap items-center">
              <Link className="primary" to="/report">
                <Camera size={19} />
                {t('Report an Issue')}
              </Link>
              <Link className="secondary" to="/guide">
                {t('Reporting guide')}
              </Link>
            </div>
            <p className="notice">
              {t(
                'Sign in to save reports and track updates. Municipal submission is separate.',
              )}
            </p>
          </div>
          <img
            className="city"
            src={city}
            srcSet={smallCity + ' 720w, ' + city + ' 1320w'}
            sizes="(max-width: 639px) 89vw, (max-width: 1366px) 47vw, 632px"
            alt="Illustration of a yellow taxi and tram beside Kolkata’s Howrah Bridge"
            fetchPriority="high"
          />
        </div>
      </section>
      <section className="wrap section">
        <div className="line">
          <h2>{t('What did you notice?')}</h2>
          <Next to="/categories">{t('View all categories')}</Next>
        </div>
        <IssueLinks />
      </section>
      <section className="band">
        <div className="wrap strip">
          <ol className="journey">
            {[
              t('Photograph the problem'),
              t('Describe and locate it'),
              t('Submit the report'),
              t('Track progress'),
            ].map((step, i) => (
              <li key={t(step)}>
                <small>{i + 1}</small>
                {t(step)}
              </li>
            ))}
          </ol>
        </div>
      </section>
    </>
  )
}
