import { useState } from 'react'
export function useAppearance() {
  const [dark, setDark] = useState(() => {
    try {
      return (
        (localStorage.getItem('appearance') ??
          (matchMedia('(prefers-color-scheme:dark)').matches
            ? 'dark'
            : 'light')) === 'dark'
      )
    } catch {
      return false
    }
  })
  function toggle() {
    setDark(!dark)
    try {
      localStorage.setItem('appearance', dark ? 'light' : 'dark')
    } catch {
      /* Retain in-memory appearance when local storage is blocked. */
    }
  }
  return { dark, toggle }
}
