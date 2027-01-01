import { Link } from 'react-router-dom'
import { Camera, MapPin } from 'lucide-react'
import city from '../assets/kolkata-1320.webp'
import smallCity from '../assets/kolkata-720.webp'
import { Metadata, Next } from '../components/Page'
import { IssueLinks } from '../features/IssueLinks'

export function Home({ guide = false }: { guide?: boolean }) {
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
              Kolkata, West Bengal
            </p>
            <h1>
              Start with <span className="block">a photo.</span>
            </h1>
            <p className="lead">
              From potholes to blocked drains, show what you saw in Kolkata. Add
              a photo if it’s safe, describe the problem and tell us where it
              is.
            </p>
            <div className="actions flex flex-wrap items-center">
              <Link className="primary" to="/report">
                <Camera size={19} /> Report an Issue
              </Link>
              <Link className="secondary" to="/guide">
                Reporting guide
              </Link>
            </div>
            <p className="notice">
              Draft on your device only. Submission and tracking are coming
              later.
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
          <h2>What did you notice?</h2>
          <Next to="/categories">View all categories</Next>
        </div>
        <IssueLinks />
      </section>
      <section className="band">
        <div className="wrap strip">
          <ol className="journey">
            {[
              'Photograph the problem',
              'Describe and locate it',
              'Submit the report',
              'Track progress',
            ].map((step, i) => (
              <li key={step}>
                <small>
                  {i + 1} · {i < 2 ? 'Available now' : 'Coming later'}
                </small>
                {step}
              </li>
            ))}
          </ol>
        </div>
      </section>
    </>
  )
}
