import { type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'

export function Metadata({
  title,
  description,
}: {
  title: string
  description: string
}) {
  const label = title + ' · CivicSense AI'
  return (
    <>
      <title>{label}</title>
      <meta name="description" content={description} />
      <meta property="og:title" content={label} />
      <meta property="og:description" content={description} />
    </>
  )
}

export function Page({
  title,
  description,
  children,
}: {
  title: string
  description: string
  children: ReactNode
}) {
  return (
    <div className="wrap section page">
      <Metadata title={title} description={description} />
      {children}
    </div>
  )
}

export function Next({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link className="next" to={to}>
      {children}
      <ArrowRight size={17} />
    </Link>
  )
}

export function NotFound() {
  return (
    <Page
      title="Page not found"
      description="Return to the CivicSense AI public site."
    >
      <meta name="robots" content="noindex" />
      <div className="reading">
        <p className="eyebrow">404</p>
        <h1>Page not found</h1>
        <p>Check the link or start again from the public guide.</p>
        <Next to="/">Return home</Next>
      </div>
    </Page>
  )
}
