import { Account, destination } from '../app/auth'
import { useContext, useEffect, useRef, useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { Camera, Menu, Moon, Sun, X } from 'lucide-react'
import { mainLinks } from '../app/navigation'

export function Brand() {
  return (
    <Link
      className="brand inline-flex items-center"
      to="/"
      aria-label="CivicSense AI home"
    >
      <img width="32" height="32" src="/mark.svg" alt="" />
      CivicSense<span>AI</span>
    </Link>
  )
}

export function Header({
  dark,
  toggle,
}: {
  dark: boolean
  toggle: () => void
}) {
  const { session, logout, error } = useContext(Account)
  const [open, setOpen] = useState(false)
  const menu = useRef<HTMLButtonElement>(null)
  const first = useRef<HTMLAnchorElement>(null)
  useEffect(() => {
    if (open) first.current?.focus()
  }, [open])
  return (
    <header
      onKeyDown={(e) => {
        if (open && e.key === 'Escape') {
          setOpen(false)
          menu.current?.focus()
        }
      }}
    >
      <div className="wrap topbar">
        <Brand />
        <nav
          id="links"
          aria-label="Main"
          className={open ? 'opened' : ''}
          onClick={() => setOpen(false)}
        >
          {mainLinks.map(([path, name], i) => (
            <NavLink ref={i === 0 ? first : undefined} key={path} to={path}>
              {name}
            </NavLink>
          ))}
          {session ? (
            <>
              <NavLink to={destination(session.user.role, null)}>
                Account
              </NavLink>
              <button className="sign-out" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login">Login</NavLink>
              <NavLink to="/register">Register</NavLink>
            </>
          )}
          <NavLink className="compact-only" to="/report">
            <Camera size={18} /> Report an Issue
          </NavLink>
        </nav>
        <div className="flex items-center gap-2">
          <button
            className="square"
            aria-label={dark ? 'Use light theme' : 'Use dark theme'}
            onClick={toggle}
          >
            {dark ? <Sun /> : <Moon />}
          </button>
          <NavLink className="header-action" to="/report">
            <Camera size={18} /> Report an Issue
          </NavLink>
          <button
            ref={menu}
            className="square menu"
            aria-controls="links"
            aria-expanded={open}
            aria-label={open ? 'Close menu' : 'Open menu'}
            onClick={() => setOpen(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </div>
      {error && (
        <p className="wrap" role="alert">
          {error}
        </p>
      )}
    </header>
  )
}
