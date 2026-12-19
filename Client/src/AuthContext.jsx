import { createContext, useContext, useEffect, useState } from 'react'
import { request } from './api'

const AuthContext = createContext(null)
const key = 'drs.accessToken'
const expired = 'Sesija je istekla. Prijavite se ponovo.'

export function useAuth() {
  return useContext(AuthContext)
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem(key))
  const [user, setUser] = useState(null)
  const [notice, setNotice] = useState('')

  function logout(message = '') {
    sessionStorage.removeItem(key)
    setToken(null)
    setUser(null)
    setNotice(message)
  }

  async function login(credentials) {
    const result = await request('auth/login', { method: 'POST', body: credentials })
    sessionStorage.setItem(key, result.access_token)
    setToken(result.access_token)
    setUser(result.user)
    setNotice('')
  }

  async function api(path, options = {}) {
    try {
      return await request(path, { ...options, token })
    } catch (error) {
      if (error.status === 401 && sessionStorage.getItem(key) === token) logout(expired)
      throw error
    }
  }

  useEffect(() => {
    if (!token) return
    // Klijent koristi exp samo za tajmer. Potpis i dozvole proverava Engine.
    let delay
    try {
      const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
      delay = JSON.parse(atob(payload)).exp * 1000 - Date.now()
    } catch {
      delay = 0
    }
    if (!Number.isFinite(delay) || delay <= 0) {
      logout(expired)
      return
    }
    const timer = setTimeout(() => logout(expired), delay)
    const controller = new AbortController()
    if (!user) {
      request('auth/me', { token, signal: controller.signal })
        .then(data => { if (!controller.signal.aborted) setUser(data.user) })
        .catch(error => {
          if (!controller.signal.aborted) logout(error.status === 401 ? expired : error.message)
        })
    }
    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [token, user])

  return (
    <AuthContext.Provider value={{ user, login, logout, notice, api }}>
      {token && !user ? <p role="status">Provera prijave…</p> : children}
    </AuthContext.Provider>
  )
}
