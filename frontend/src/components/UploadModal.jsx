import React, { useState, useRef } from 'react'
import { Spinner, ErrorBox } from './UI'
import styles from './UploadModal.module.css'

export default function UploadModal({ onClose, onUpload }) {
  const [file, setFile] = useState(null)
  const [drag, setDrag] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef()

  const handleFile = (f) => { setFile(f); setError('') }

  const handleUpload = async () => {
    if (!file) return
    setLoading(true)
    setError('')
    try {
      await onUpload(file)
      onClose()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.overlay} onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className={styles.modal}>
        <h2 className={styles.title}>Upload document</h2>

        <ErrorBox message={error} />

        <div
          className={`${styles.dropZone} ${drag ? styles.drag : ''}`}
          onClick={() => inputRef.current.click()}
          onDrop={(e) => { e.preventDefault(); setDrag(false); if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]) }}
          onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
          onDragLeave={() => setDrag(false)}
        >
          <input
            ref={inputRef}
            type="file"
            style={{ display: 'none' }}
            accept=".pdf,.docx,.txt,.md"
            onChange={(e) => e.target.files[0] && handleFile(e.target.files[0])}
          />
          {file ? (
            <>
              <p className={styles.fileName}>{file.name}</p>
              <p className={styles.fileMeta}>{(file.size / 1024).toFixed(1)} KB</p>
            </>
          ) : (
            <>
              <UploadIcon />
              <p className={styles.dropTitle}>Drop file here</p>
              <p className={styles.dropSub}>PDF, DOCX, TXT — click to browse</p>
            </>
          )}
        </div>

        <div className={styles.actions}>
          <button className={styles.cancelBtn} onClick={onClose}>Cancel</button>
          <button className={styles.uploadBtn} disabled={!file || loading} onClick={handleUpload}>
            {loading ? <><Spinner size="sm" light /> Uploading…</> : 'Upload'}
          </button>
        </div>
      </div>
    </div>
  )
}

function UploadIcon() {
  return (
    <svg width="32" height="32" viewBox="0 0 32 32" fill="none" style={{ margin: '0 auto 10px', display: 'block', opacity: 0.3 }}>
      <path d="M16 22V13m0 0-4 4m4-4 4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M10 24h12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}
