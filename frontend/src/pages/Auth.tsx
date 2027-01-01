import { useContext, useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { ArrowRight, KeyRound, Mail, ShieldCheck } from 'lucide-react'
import { Account, api, destination } from '../app/auth'
import { Metadata } from '../components/Page'
import '../styles/auth.css'

const copy = {
  '/login': ['Login', 'Enter your CivicSense AI account details.'],
  '/register': [
    'Register',
    'Start with your email. Set your password after verification.',
  ],
  '/verify-email': [
    'Verify email',
    'If eligible, your verification code is in the local development mailbox. Use the latest code within 15 minutes.',
  ],
  '/forgot-password': [
    'Forgot password',
    'Request a one-time code to choose a new password.',
  ],
  '/reset-password': [
    'Reset password',
    'If eligible, your reset code is in the local development mailbox. Use it within 15 minutes.',
  ],
} as const

export function Component() {
  const { pathname } = useLocation()
  return <Form key={pathname} path={pathname as keyof typeof copy} />
}

function Form({ path }: { path: keyof typeof copy }) {
  const [title, description] = copy[path]
  const login = path === '/login',
    verify = path === '/verify-email',
    reset = path === '/reset-password'
  const [show, setShow] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState(false)
  const { change } = useContext(Account)
  const navigate = useNavigate()
  const location = useLocation()
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (busy) return
    const data = new FormData(e.currentTarget)
    const field = (name: string) => String(data.get(name) ?? '')
    const email = field('email').trim(),
      password = field('password'),
      code = field('code').trim()
    setBusy(true)
    setError('')
    try {
      if (login) {
        const result = await api.login({ email, password })
        change(result)
        navigate(
          destination(
            result.user.role,
            new URLSearchParams(location.search).get('next'),
          ),
          { replace: true },
        )
      } else if (verify || reset) {
        if (verify) await api.verify({ code, password, name: field('name') })
        else {
          await api.reset({ code, password })
          change(null)
        }
        setDone(true)
      } else {
        const register = path === '/register'
        await (register ? api.register : api.forgot)({ email })
        navigate(register ? '/verify-email' : '/reset-password')
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Please try again.')
    } finally {
      setBusy(false)
    }
  }
  const Icon = login ? KeyRound : verify || reset ? ShieldCheck : Mail
  return (
    <div className="account-area">
      <Metadata title={title} description={description} />
      <section className="account-panel">
        <Icon size={28} aria-hidden />
        <h1>{title}</h1>
        {done ? (
          <div role="status">
            <p>
              {verify
                ? 'Email verified. Your citizen account is ready.'
                : 'Password changed. Previous sessions have ended.'}
            </p>
            <Link to="/login">
              Continue to login <ArrowRight size={16} />
            </Link>
          </div>
        ) : (
          <>
            <p>{description}</p>
            <form onSubmit={submit} aria-busy={busy}>
              {verify && (
                <label>
                  Display name
                  <input
                    name="name"
                    autoComplete="name"
                    required
                    maxLength={100}
                  />
                </label>
              )}
              {verify || reset ? (
                <label>
                  One-time code
                  <input
                    name="code"
                    autoComplete="one-time-code"
                    spellCheck={false}
                    required
                    minLength={43}
                    maxLength={43}
                  />
                </label>
              ) : (
                <label>
                  Email address
                  <input
                    name="email"
                    type="email"
                    autoComplete="username"
                    required
                    maxLength={254}
                    placeholder="name@example.org"
                    pattern={
                      login
                        ? undefined
                        : '.+@[Ee][Xx][Aa][Mm][Pp][Ll][Ee]\\.[Oo][Rr][Gg]'
                    }
                  />
                </label>
              )}
              {(login || verify || reset) && (
                <div>
                  <label htmlFor="pass">
                    {login ? 'Password' : 'New password'}
                  </label>
                  <div className="pass-field">
                    <input
                      id="pass"
                      name="password"
                      type={show ? 'text' : 'password'}
                      autoComplete={login ? 'current-password' : 'new-password'}
                      required
                      minLength={15}
                      maxLength={128}
                      aria-describedby="pass-help"
                    />
                    <button
                      type="button"
                      aria-label={show ? 'Hide password' : 'Show password'}
                      onClick={() => setShow(!show)}
                    >
                      {show ? 'Hide' : 'Show'}
                    </button>
                  </div>
                  <small id="pass-help">
                    15–128 characters. Use a unique passphrase.
                  </small>
                </div>
              )}
              {error && <p role="alert">{error}</p>}
              <button className="account-submit" disabled={busy}>
                {busy
                  ? 'Please wait…'
                  : login
                    ? 'Login'
                    : verify
                      ? 'Verify and create account'
                      : reset
                        ? 'Save new password'
                        : path === '/register'
                          ? 'Request verification code'
                          : 'Request reset code'}{' '}
                <ArrowRight size={18} />
              </button>
            </form>
            <div className="account-links">
              {login ? (
                <>
                  <Link to="/forgot-password">Forgot password?</Link>
                  <Link to="/register">Register</Link>
                </>
              ) : (
                <Link to="/login">Back to login</Link>
              )}
              {verify && <Link to="/register">Request a new code</Link>}
              {reset && <Link to="/forgot-password">Request a new code</Link>}
            </div>
          </>
        )}
        <p className="account-note">
          Local development only. Use synthetic @example.org accounts. No
          external email is sent.
        </p>
      </section>
    </div>
  )
}
