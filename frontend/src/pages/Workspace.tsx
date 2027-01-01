import { useContext, useEffect, useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { Account, api, ApiError, type Role } from '../app/auth'
import { Page } from '../components/Page'

export function Component() {
  const { session, error } = useContext(Account)
  const { pathname } = useLocation()
  const role = pathname === '/admin' ? 'admin' : 'citizen'
  if (session === undefined) return <p role="status">Checking session…</p>
  if (!session)
    return error ? (
      <p role="alert">{error}</p>
    ) : (
      <Navigate replace to={'/login?next=' + pathname} />
    )
  return <Access key={session.user.id + role + session.expires} role={role} />
}
function Access({ role }: { role: Role }) {
  const [state, set] = useState<string | null>('Checking access…')
  const { change } = useContext(Account)
  useEffect(() => {
    let active = true
    api
      .access(role)
      .then(() => {
        if (active) set(null)
      })
      .catch((e) => {
        if (!active) return
        if (e instanceof ApiError && e.status === 401) change(null)
        else set(e.message)
      })
    return () => {
      active = false
    }
  }, [role])
  return (
    <Page title="Account" description="Private account access">
      <h1>
        {state === null
          ? role === 'admin'
            ? 'Administrator account'
            : 'Citizen account'
          : 'Account access'}
      </h1>
      <p role="status">
        {state ??
          'Interim development workspace. Dashboard features are not available yet.'}
      </p>
      <Link className="inline-flex min-h-11 items-center underline" to="/">
        Back home
      </Link>
    </Page>
  )
}
