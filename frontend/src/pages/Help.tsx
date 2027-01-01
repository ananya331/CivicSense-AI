import { useState } from 'react'
import { Plus } from 'lucide-react'
import { Page, Next } from '../components/Page'
const faq = [
  [
    'Can I submit a report today?',
    'You can prepare a draft and preview a photo on this device. Login, submission and tracking are unavailable here.',
  ],
  [
    'Which category should I choose?',
    'Pick the most specific visible issue. For example, use drainage for standing water and garbage for a pile of waste. Choose other issues if nothing fits.',
  ],
  [
    'Will a report reach the government?',
    'No. CivicSense AI does not send reports to a municipal authority or verify repairs.',
  ],
  [
    'Is a photo or GPS required?',
    'No. Prepare a written description with a locality and public landmark. If a camera is available, you can take a photo or choose one from your gallery. Location is entered by hand.',
  ],
  [
    'Why is my ward missing?',
    'The historical Kolkata file omits wards 142–144. This does not mean the wards are invalid.',
  ],
  [
    'Does AI decide what to report?',
    'Choose the issue yourself. In future, a photo may help suggest a category that you can change.',
  ],
  [
    'Can I change the appearance?',
    'Use the sun or moon button in the header. If your browser allows it, your choice will persist on this device.',
  ],
]
export function Component() {
  const [query, setQuery] = useState('')
  const matches = faq.filter((pair) =>
    pair.join(' ').toLowerCase().includes(query.toLowerCase().trim()),
  )
  return (
    <Page
      title="Help centre"
      description="Find answers about categories, submissions, privacy and the limits of the public guide."
    >
      <div className="split">
        <div>
          <p className="eyebrow">Support</p>
          <h1>Help centre</h1>
          <label htmlFor="search">Search questions and answers</label>
          <input
            id="search"
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Try “ward” or “photo”"
          />
          <Next to="/contact">Contact the project</Next>
        </div>
        <div>
          <p role="status">
            {matches.length
              ? matches.length +
                (matches.length === 1
                  ? ' matching question'
                  : ' matching questions')
              : 'No answers found. Try a shorter search.'}
          </p>
          {matches.length === 0 && (
            <button className="secondary" onClick={() => setQuery('')}>
              Clear search
            </button>
          )}
          {matches.map(([q, a]) => (
            <details key={q}>
              <summary>
                {q}
                <Plus size={19} />
              </summary>
              <p>{a}</p>
            </details>
          ))}
        </div>
      </div>
    </Page>
  )
}
