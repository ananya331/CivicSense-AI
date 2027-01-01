import { Page, Next } from '../components/Page'
export function Component() {
  return (
    <Page
      title="How it works"
      description="Learn what to include in a civic report and what independent review statuses mean."
    >
      <p className="eyebrow">Resident guide</p>
      <h1>How it works</h1>
      <div className="atlas">
        <ol className="process">
          {[
            [
              'Photograph the problem',
              'Choose a photo or take one from a safe spot. If you prefer, skip the photo and use a written description.',
            ],
            [
              'Describe and locate it',
              'Choose a category and explain the impact. Enter a locality and a nearby landmark by hand.',
            ],
            [
              'Submit the report · Coming later',
              'After sign-in becomes available, you will be able to confirm the details before sharing them with CivicSense AI.',
            ],
            [
              'Track progress · Coming later',
              'You will be able to follow the review and see its outcome. A status change here does not confirm a municipal repair.',
            ],
          ].map(([title, text], i) => (
            <li key={title}>
              <span>0{i + 1}</span>
              <div>
                <h2>{title}</h2>
                <p>{text}</p>
              </div>
            </li>
          ))}
        </ol>
        <aside className="paper">
          <h2>Available today</h2>
          <p>
            Prepare a draft on your device. The public site doesn’t take
            submissions or track individual cases yet.
          </p>
          <Next to="/report">Prepare a report</Next>
          <Next to="/guide">Open reporting guide</Next>
          <p>
            For municipal action, contact the responsible authority directly.
          </p>
        </aside>
      </div>
    </Page>
  )
}
