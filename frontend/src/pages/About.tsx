import { Next, Page } from '../components/Page'
export function Component() {
  return (
    <Page
      title="About CivicSense"
      description="Why CivicSense AI starts in Kolkata and how the project approaches independent civic reporting in India."
    >
      <div className="split">
        <div>
          <p className="eyebrow">About CivicSense AI</p>
          <h1>
            India’s cities, <span>street by street.</span>
          </h1>
          <p className="lead">
            “The road is bad” tells us little. Which stretch? Is it cracked,
            flooded or missing a piece of its surface?
          </p>
        </div>
        <div className="story">
          <section>
            <h2>What we’re building</h2>
            <p>
              An independent service to help residents describe infrastructure
              problems consistently and follow a report through an independent
              review process. You can prepare a draft on this device today.
            </p>
          </section>
          <section>
            <h2>Why Kolkata first</h2>
            <p>
              A city of lanes, main roads and changing ward boundaries makes
              local detail essential. We start with Kolkata, West Bengal, while
              designing for other cities, states and union territories across
              India.
            </p>
            <Next to="/explore">Explore Kolkata</Next>
          </section>
          <section>
            <h2>People choose the category</h2>
            <p>
              You choose the issue yourself. In future, AI may suggest a
              category based on your photo. You’ll be able to change it or
              continue without a suggestion.
            </p>
          </section>
          <section>
            <h2>Independent by design</h2>
            <p>
              We have no automatic connection to Kolkata Municipal Corporation
              or any government authority. For official action, use the relevant
              authority’s own channel.
            </p>
          </section>
        </div>
      </div>
    </Page>
  )
}
