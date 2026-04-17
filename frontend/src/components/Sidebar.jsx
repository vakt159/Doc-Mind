import React from 'react'
import { NavLink } from 'react-router-dom'
import { Badge } from './UI'
import styles from './Sidebar.module.css'

const IconDoc = () => (
  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.2">
    <path d="M4 2h6l3 3v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z" />
    <path d="M10 2v3h3" />
  </svg>
)

const IconAsk = () => (
  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.2">
    <path d="M2 3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1H5l-3 2V3z" />
  </svg>
)

export default function Sidebar({ user, docCount, onLogout }) {
  const initials = user?.email?.slice(0, 2).toUpperCase() || '?'

  return (
    <aside className={styles.sidebar}>
      <div className={styles.logo}>
        <span>Doc<em>Mind</em></span>
      </div>

      <nav className={styles.nav}>
        <NavLink
          to="/documents"
          className={({ isActive }) =>
            `${styles.navItem} ${isActive ? styles.active : ''}`
          }
        >
          <IconDoc />
          Documents
          <Badge count={docCount} />
        </NavLink>

        <NavLink
          to="/ask"
          className={({ isActive }) =>
            `${styles.navItem} ${isActive ? styles.active : ''}`
          }
        >
          <IconAsk />
          Ask
        </NavLink>
      </nav>

      <div className={styles.footer}>
        <div className={styles.userRow}>
          <div className={styles.avatar}>{initials}</div>
          <span className={styles.email}>{user?.email}</span>
        </div>
        <button className={styles.logoutBtn} onClick={onLogout}>
          Sign out
        </button>
      </div>
    </aside>
  )
}
