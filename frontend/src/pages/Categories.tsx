import { Link, useParams } from 'react-router-dom'
import { Check, ArrowRight } from 'lucide-react'
import { Page, Next, NotFound } from '../components/Page'
import { IssueLinks, icons, clues } from '../features/IssueLinks'
import { issues, isIssue } from '../features/issues'

export function Categories() {
  return (
    <Page
      title="Issue categories"
      description="Compare six types of local infrastructure issues and choose the closest match."
    >
      <div className="split">
        <div>
          <p className="eyebrow">Reporting handbook</p>
          <h1>Issue categories</h1>
          <p>
            Choose the closest match for what you can see. Open a category for
            details to include and tips on distinguishing similar problems.
          </p>
          <Next to="/help">Help choosing an issue</Next>
        </div>
        <IssueLinks directory />
      </div>
    </Page>
  )
}
export function Category() {
  const { category } = useParams()
  if (!isIssue(category)) return <NotFound />
  const Icon = icons[category],
    issue = issues[category]
  return (
    <Page
      title={issue.name + ' reporting guide'}
      description={
        clues[category][0] + '. Learn what to record in a civic report.'
      }
    >
      <Next to="/categories">All issue categories</Next>
      <div className="split detail">
        <div>
          <Icon size={46} />
          <h1>{issue.name}</h1>
          <p className="lead">{clues[category][0]}.</p>
          <p>{clues[category][1]}</p>
        </div>
        <section className="paper">
          <h2>What to record</h2>
          <ul>
            {[
              issue.hint,
              'Give a locality and a nearby public landmark.',
              'Note when you first saw it and whether access is affected.',
            ].map((text) => (
              <li key={text}>
                <Check size={19} />
                {text}
              </li>
            ))}
          </ul>
          <Link className="primary" to={'/report?category=' + category}>
            Prepare a report <ArrowRight size={17} />
          </Link>
          <p className="notice">Draft only. Nothing is submitted.</p>
          <Next to={'/guide/' + category}>Reporting guide</Next>
        </section>
      </div>
    </Page>
  )
}
