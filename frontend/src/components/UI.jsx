import React from 'react'
import styles from './UI.module.css'

export function Spinner({ size = 'md', light = false }) {
  return (
    <span
      className={styles.spinner}
      data-size={size}
      data-light={light}
      aria-label="Loading"
    />
  )
}

export function ErrorBox({ message }) {
  if (!message) return null
  return <div className={styles.errorBox}>{message}</div>
}

export function StatusPill({ status }) {
  const cls =
    status === 'PROCESSED'
      ? styles.processed
      : status === 'PROCESSING'
      ? styles.processing
      : styles.failed

  return <span className={`${styles.pill} ${cls}`}>{status}</span>
}

export function Badge({ count }) {
  if (!count) return null
  return <span className={styles.badge}>{count}</span>
}
