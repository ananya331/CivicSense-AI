import { createContext, useEffect, useRef, useState } from 'react'
export type Role = 'citizen' | 'admin'
export type Identity = {
  user: { id: string; email: string; name: string; role: Role }
  expires: string
}
type Address = { email: string }
type Password = { password: string }
type Change = Password & { code: string }
export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}
async function request<T>(path: string, body?: object): Promise<T> {
  let response: Response
  try {
    response = await fetch('/api/auth/' + path, {
      method: body ? 'POST' : 'GET',
      credentials: 'same-origin',
      cache: 'no-store',
      redirect: 'error',
      signal: AbortSignal.timeout(12000),
      headers: body
        ? { 'Content-Type': 'application/json', 'X-Civic-Request': '1' }
        : {},
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError(
      0,
      'Cannot reach account services. Check the connection and retry.',
    )
  }
  if (!response.ok) {
    const messages: Record<number, string> = {
      400: 'This code is invalid or expired. Request a new one.',
      401: 'Check your email and password and try again.',
      403: 'This action is unavailable for your account.',
      409: 'Request a fresh code or try logging in.',
      422: 'Check the fields and use a longer, less predictable passphrase.',
      429: 'Too many attempts. Wait one minute and try again.',
    }
    throw new ApiError(
      response.status,
      messages[response.status] ??
        'Account services unavailable. Try again later.',
    )
  }
  if (response.status === 204 || response.status === 202) return undefined as T
  return response.json()
}
export const api = {
  session: () => request<Identity | null>('session'),
  login: (input: Address & Password) => request<Identity>('login', input),
  register: (input: Address) => request<void>('register', input),
  forgot: (input: Address) => request<void>('forgot', input),
  verify: (input: Change & { name: string }) => request<void>('verify', input),
  reset: (input: Change) => request<void>('reset', input),
  logout: () => request<void>('logout', {}),
  access: (role: Role) => request<Identity['user']>(role),
}
export function destination(role: Role, next: string | null) {
  if (next === '/dashboard' && role === 'citizen') return next
  if (next === '/admin' && role === 'admin') return next
  return role === 'admin' ? '/admin' : '/dashboard'
}
export function useSession() {
  const [session, set] = useState<Identity | null | undefined>()
  const [error, setError] = useState('')
  const version = useRef(0)
  function update(value: Identity | null) {
    version.current++
    setError('')
    set(value)
  }
  useEffect(() => {
    function refresh() {
      const id = ++version.current
      api
        .session()
        .then((value) => {
          if (version.current === id) update(value)
        })
        .catch(() => {
          if (id === version.current) {
            set(null)
            setError('Account services unavailable. Refresh to retry.')
          }
        })
    }
    refresh()
    const channel = new BroadcastChannel('civic-account')
    channel.onmessage = refresh
    function resume(event: PageTransitionEvent) {
      if (event.persisted) refresh()
    }
    window.addEventListener('pageshow', resume)
    return () => {
      version.current++
      channel.close()
      window.removeEventListener('pageshow', resume)
    }
  }, [])
  useEffect(() => {
    if (!session) return
    const timer = setTimeout(
      () => update(null),
      Math.max(0, Date.parse(session.expires) - Date.now()),
    )
    return () => clearTimeout(timer)
  }, [session])
  function change(value: Identity | null) {
    update(value)
    const channel = new BroadcastChannel('civic-account')
    channel.postMessage('refresh')
    channel.close()
  }
  async function logout() {
    try {
      await api.logout()
      change(null)
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) change(null)
      else setError('Logout failed. Check your connection and retry.')
    }
  }
  return { session, error, change, logout }
}
export const Account = createContext<ReturnType<typeof useSession>>(null!)
