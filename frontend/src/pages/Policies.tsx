import { useLocale } from '../app/locale'
import { Next, Page } from '../components/Page'
const privacy = [
  [
    'Removing test records',
    'Contact the local operator in person to remove your test account, reports and evidence. Enter your password yourself. Never send passwords or codes. Downloads and backups require separate cleanup.',
  ],
  [
    'What the site uses',
    'Requesting a suggestion, when available, sends your description and photo for processing. Only submission saves a report with its location and optional GPS. Use test data only. You and platform administrators can review it until the operator removes it. Leaving clears your draft. Your camera may keep a copy.',
  ],
  [
    'On your device',
    'The theme switch stores appearance and language preferences in local storage. Clear this site’s browser data to reset it. Category links can appear in your browser history. Never put personal details in a URL.',
  ],
  [
    'External links',
    'GitHub, DataMeet and licence links lead to other websites. Their own privacy practices apply when you follow them. Avoid sharing personal information in public issues.',
  ],
  [
    'Scope of this policy',
    'Local account testing uses synthetic @example.org addresses only. Use a made-up name and a unique test password. The local database keeps account details, password hashes and audit events. Codes expire after 15 minutes and remain in a private development mailbox. No external email is sent. A four-hour HttpOnly session cookie supports login. Logout revokes the session. Report drafts stay separate.',
  ],
]
const terms = [
  [
    'Use of the guide',
    'Use the material to prepare observations about public infrastructure. This site does not submit an official complaint or offer an emergency response.',
  ],
  [
    'Independent status',
    'CivicSense AI is independent. It has no automatic municipal integration and makes no promise of inspection, response time or repair.',
  ],
  [
    'Location information',
    'The Kolkata reference uses historical data with gaps and overlaps. Check current boundaries with the responsible authority before relying on them.',
  ],
  [
    'Responsible participation',
    'Respect privacy and avoid publishing identifying details. Follow the linked licence when reusing the historical ward figure.',
  ],
]
function Policy({ title, sections }: { title: string; sections: string[][] }) {
  const { t } = useLocale()
  return (
    <Page
      title={t(title)}
      description={
        title +
        ' for the independent CivicSense AI public guide and its historical city information.'
      }
    >
      <article className="reading">
        <p className="eyebrow">{t('Public website')} </p>
        <h1>{t(title)}</h1>
        {sections.map(([name, body], i) => (
          <section key={t(name ?? '')}>
            <h2>
              {i + 1}. {t(name ?? '')}
            </h2>
            <p>{t(body ?? '')}</p>
          </section>
        ))}
        <Next to="/contact">{t('Questions about this policy')} </Next>
      </article>
    </Page>
  )
}
export function Privacy() {
  return <Policy title="Privacy policy" sections={privacy} />
}
export function Terms() {
  return <Policy title="Terms" sections={terms} />
}
