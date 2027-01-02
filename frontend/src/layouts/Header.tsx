import { useLocale } from '../app/locale'
import { setLanguage } from '../app/locale'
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
  const { lang, t } = useLocale()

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
          onClick={(e) => {
            if ((e.target as HTMLElement).closest('a,button')) setOpen(false)
          }}
        >
          {mainLinks.map(([path, name], i) => (
            <NavLink ref={i === 0 ? first : undefined} key={path} to={path}>
              {t(name)}
            </NavLink>
          ))}
          {session ? (
            <>
              <NavLink to={destination(session.user.role, null)}>
                {t('Account')}
              </NavLink>
              <button className="sign-out" onClick={logout}>
                {t('Logout')}
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login">{t('Login')}</NavLink>
              <NavLink to="/register">{t('Register')}</NavLink>
            </>
          )}
          <NavLink className="compact-only" to="/report">
            <Camera size={18} />
            {t('Report an Issue')}
          </NavLink>
          <select
            className="language"
            aria-label="Language / भाषा / ভাষা"
            value={lang}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="bn">বাংলা</option>
          </select>
        </nav>
        <div className="flex items-center gap-2">
          <button
            className="square"
            aria-label={dark ? t('Use light theme') : t('Use dark theme')}
            onClick={toggle}
          >
            {dark ? <Sun /> : <Moon />}
          </button>
          <NavLink className="header-action" to="/report">
            <Camera size={18} />
            {t('Report an Issue')}
          </NavLink>
          <button
            ref={menu}
            className="square menu"
            aria-controls="links"
            aria-expanded={open}
            aria-label={open ? t('Close menu') : t('Open menu')}
            onClick={() => setOpen(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </div>
      {error && (
        <p className="wrap" role="alert">
          {t(error)}
        </p>
      )}
    </header>
  )
}
