import { Page, Next } from '../components/Page'
import wards from '../assets/wards.png'
export function Component() {
  return (
    <Page
      title="Explore Kolkata"
      description="Inspect the historical Kolkata ward reference and understand missing wards, geometry repairs and overlap."
    >
      <p className="eyebrow">Explore city / West Bengal</p>
      <h1>Kolkata ward reference</h1>
      <div className="atlas">
        <figure>
          <a href={wards} target="_blank" rel="noreferrer">
            <img
              src={wards}
              alt="Open the historical Kolkata ward boundaries and area distribution at full size in a new tab"
            />
          </a>
          <figcaption>
            Historical geography · Select the figure to enlarge. Adapted from{' '}
            <a href="https://github.com/datameet/Municipal_Spatial_Data/blob/master/Kolkata/Readme.md">
              DataMeet Trust, Pune chapter
            </a>{' '}
            under{' '}
            <a href="https://creativecommons.org/licenses/by-sa/2.5/in/">
              CC BY-SA 2.5 India
            </a>
            . Projected, repaired and rendered for area analysis.
          </figcaption>
        </figure>
        <div className="story">
          <section>
            <h2>141 historical wards</h2>
            <p>
              Wards 142, 143 and 144 are absent. These boundaries are historical
              and haven’t been verified against today’s municipal limits.
            </p>
          </section>
          <section>
            <h2>Where the lines overlap</h2>
            <p>
              Ward 36 had a self-intersection. We repaired a working copy for
              measurement. Of 167 overlapping ward pairs, 39 shared more than
              one square metre. The source boundaries remain unchanged.
            </p>
          </section>
          <section>
            <h2>What the figure shows</h2>
            <p>
              Ward size varies widely. Area alone says nothing about how many
              problems residents face. No complaints, personal locations or
              photographs appear here.
            </p>
            <Next to="/help">Questions about ward coverage</Next>
          </section>
        </div>
      </div>
    </Page>
  )
}
