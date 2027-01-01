import { Account, useSession } from '../app/auth'
import { useLayoutEffect, useRef } from 'react'
import {
  NavLink,
  Outlet,
  ScrollRestoration,
  useLocation,
  useNavigation,
} from 'react-router-dom'
import { Header, Brand } from './Header'
import { mainLinks, policyLinks, supportLinks } from '../app/navigation'
import { useAppearance } from '../hooks/useAppearance'

export function PublicLayout() {
  const account = useSession()
  const appearance = useAppearance()
  const { pathname } = useLocation()
  const main = useRef<HTMLElement>(null)
  const previous = useRef(pathname)
  const pending = useNavigation().state === 'loading'
  useLayoutEffect(() => {
    if (previous.current !== pathname && !pathname.startsWith('/guide'))
      main.current?.focus({ preventScroll: true })
    previous.current = pathname
  }, [pathname])
  return (
    <Account.Provider value={account}>
      <div className={appearance.dark ? 'site dark' : 'site'}>
        <a href="#main" className="skip">
          Skip to content
        </a>
        <Header key={pathname} {...appearance} />
        {pending && (
          <div role="status" className="loading">
            Opening page…
          </div>
        )}
        <main id="main" ref={main} tabIndex={-1}>
          <Outlet />
        </main>
        <footer>
          <div className="wrap foot">
            <div>
              <Brand />
              <p>
                Independent civic reporting for India.
                <br />
                No automatic government submission.
              </p>
            </div>
            {(
              [
                ['Discover', mainLinks.slice(0, 3)],
                [
                  'Reporting',
                  [
                    mainLinks[3],
                    ['/categories', 'Issue categories'],
                    ['/guide', 'Reporting guide'],
                    ['/report', 'Report an Issue'],
                  ],
                ],
                ['Support', [...supportLinks, ...policyLinks]],
              ] as const
            ).map(([label, links]) => (
              <section key={label}>
                <h2>{label}</h2>
                {links.map(([path, name]) => (
                  <NavLink end={path !== '/categories'} key={path} to={path}>
                    {name}
                  </NavLink>
                ))}
              </section>
            ))}
          </div>
        </footer>
        <ScrollRestoration />
      </div>
    </Account.Provider>
  )
}
