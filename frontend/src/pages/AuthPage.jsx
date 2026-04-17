import React, { useState } from 'react'
import { Spinner, ErrorBox } from '../components/UI'
import styles from './AuthPage.module.css'

export default function AuthPage({ onLogin, onSignup }) {
  const [tab, setTab] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async () => {
    setError('')
    setLoading(true)
    try {
      if (tab === 'login') {
        await onLogin(email, password)
      } else {
        await onSignup(email, password)
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const onKey = (e) => e.key === 'Enter' && submit()

  return (
    <div className={styles.wrap}>
      <div className={styles.card}>
        <div className={styles.logo}>Doc<em>Mind</em></div>
        <p className={styles.tagline}>AI-powered document analysis</p>

        <div className={styles.tabs}>
          <button
            className={`${styles.tab} ${tab === 'login' ? styles.active : ''}`}
            onClick={() => setTab('login')}
          >
            Sign in
          </button>
          <button
            className={`${styles.tab} ${tab === 'signup' ? styles.active : ''}`}
            onClick={() => setTab('signup')}
          >
            Sign up
          </button>
        </div>

        <ErrorBox message={error} />

        <div className={styles.field}>
          <label>Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            onKeyDown={onKey}
            placeholder="you@example.com"
            autoFocus
          />
        </div>

        <div className={styles.field}>
          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            onKeyDown={onKey}
            placeholder="••••••••"
          />
        </div>

        <button
          className={styles.submitBtn}
          disabled={!email || !password || loading}
          onClick={submit}
        >
          {loading
            ? <><Spinner size="sm" light /> Please wait…</>
            : tab === 'login' ? 'Sign in →' : 'Create account →'
          }
        </button>
      </div>
    </div>
  )
}
