import { useEffect, useState } from 'react'
import { flushSync } from 'react-dom'
import { useSearchParams } from 'react-router-dom'
import { LockKeyhole, MapPin } from 'lucide-react'
import { Metadata } from '../components/Page'
import { PhotoPicker } from '../features/PhotoPicker'
import { ids, isIssue, issues } from '../features/issues'
import '../styles/report.css'

export function Component() {
  const [params] = useSearchParams()
  const initial = params.get('category') ?? ''
  const [generation, setGeneration] = useState(0)
  // Also reset after a browser back-forward cache round trip.
  useEffect(() => {
    const clear = () => flushSync(() => setGeneration((value) => value + 1))
    window.addEventListener('pagehide', clear)
    return () => window.removeEventListener('pagehide', clear)
  }, [])
  return (
    <div className="wrap report">
      <Metadata
        title="Report an issue"
        description="Choose an optional photo and prepare a description and location on your device. Submission is not available yet."
      />
      <p className="eyebrow">Kolkata, West Bengal</p>
      <h1>Report an issue</h1>
      <div className="local">
        <LockKeyhole size={18} />
        <p>
          <b>On this device only.</b> Nothing is uploaded. Leaving this page
          clears your draft, including when you log in or register. Submission and tracking aren’t available yet.
        </p>
      </div>
      <div key={generation} className="workspace">
        <PhotoPicker />
        <section aria-labelledby="details-heading">
          <h2 id="details-heading">
            <span>02</span> Describe and locate
          </h2>
          <label htmlFor="issue">Issue category</label>
          <select
            id="issue"
            defaultValue={isIssue(initial) ? initial : ''}
            autoComplete="off"
          >
            <option value="">Choose a category</option>
            {ids.map((id) => (
              <option key={id} value={id}>
                {issues[id].name}
              </option>
            ))}
          </select>
          <p className="tip">
            Choose manually. AI suggestions aren’t available yet.
          </p>
          <label htmlFor="description">What did you notice?</label>
          <textarea
            id="description"
            autoComplete="off"
            spellCheck={false}
            maxLength={3000}
            rows={4}
            placeholder="Describe the problem and how it affects people."
          />
          <label htmlFor="location">
            <MapPin size={17} /> Location
          </label>
          <input
            id="location"
            autoComplete="off"
            spellCheck={false}
            maxLength={120}
            placeholder="Street, locality or nearby landmark"
          />
          <p className="tip">
            Enter the location by hand. GPS is unavailable in this preview.
          </p>
          <button
            className="secondary clear"
            onClick={() => {
              if (confirm('Clear the photo and all draft details?'))
                setGeneration((value) => value + 1)
            }}
          >
            Clear draft
          </button>
        </section>
      </div>
    </div>
  )
}
