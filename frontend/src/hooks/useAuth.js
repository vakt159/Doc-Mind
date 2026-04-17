import { useState, useCallback } from 'react'
import { login as apiLogin, signup as apiSignup } from '../api/client'

export function useAuth() {
  const [user, setUser] = useState(() => ({
    email: localStorage.getItem('email'),
    token: localStorage.getItem('token'),
  }))

  const isAuthenticated = Boolean(user.token)

  const loginFn = useCallback(async (email, password) => {
    const data = await apiLogin(email, password)
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('email', email)
    setUser({ email, token: data.access_token })
    return data
  }, [])

  const signupFn = useCallback(async (email, password) => {
    const data = await apiSignup(email, password)
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('email', email)
    setUser({ email, token: data.access_token })
    return data
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    localStorage.removeItem('email')
    setUser({ email: null, token: null })
  }, [])

  return { user, isAuthenticated, login: loginFn, signup: signupFn, logout }
}
