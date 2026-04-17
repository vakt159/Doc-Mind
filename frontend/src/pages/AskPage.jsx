import React, { useState, useEffect, useRef } from 'react'
import { ask } from '../api/client'
import { Spinner } from '../components/UI'
import styles from './AskPage.module.css'

export default function AskPage({ documents, preDoc }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [selectedIds, setSelectedIds] = useState([])
  const bottomRef = useRef()
  const textareaRef = useRef()

  // If navigated here from a doc card, pre-select that doc
  useEffect(() => {
    if (preDoc) {
      setSelectedIds([preDoc.id])
    }
  }, [preDoc])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const toggleDoc = (id) =>
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )

  const sendMessage = async () => {
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)

    try {
      const data = await ask(question, selectedIds.length ? selectedIds : null)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources },
      ])
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${e.message}`, sources: [] },
      ])
    } finally {
      setLoading(false)
    }
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const isReady = (status) => String(status).toUpperCase() === 'PROCESSED'
  const readyDocs = documents.filter((d) => isReady(d.status))

  return (
    <div className={styles.page}>
      <div className={styles.topbar}>
        <h1 className={styles.title}>Ask</h1>
        <span className={styles.subtitle}>Ask questions across your documents</span>
      </div>

      {readyDocs.length > 0 && (
        <div className={styles.filterBar}>
          <span className={styles.filterLabel}>Scope:</span>
          <span className={styles.filterHint}>
            {selectedIds.length === 0 ? 'All documents' : `${selectedIds.length} selected`}
          </span>
          <div className={styles.chips}>
            {readyDocs.map((doc) => (
              <button
                key={doc.id}
                className={`${styles.chip} ${selectedIds.includes(doc.id) ? styles.chipOn : ''}`}
                onClick={() => toggleDoc(doc.id)}
                title={doc.name}
              >
                {doc.name.length > 24 ? doc.name.slice(0, 24) + '…' : doc.name}
              </button>
            ))}
            {selectedIds.length > 0 && (
              <button className={styles.clearChip} onClick={() => setSelectedIds([])}>
                Clear
              </button>
            )}
          </div>
        </div>
      )}

      <div className={styles.messages}>
        {messages.length === 0 && (
          <div className={styles.emptyState}>
            <BubbleIcon />
            <p className={styles.emptyTitle}>Ask anything about your documents</p>
            <p className={styles.emptySub}>
              {readyDocs.length === 0
                ? 'Upload and process a document first'
                : 'Use the filter above to target specific documents'}
            </p>
            {readyDocs.length > 0 && (
              <div className={styles.suggestions}>
                {['Summarise the key findings', 'What are the main risks?', 'List action items'].map((s) => (
                  <button
                    key={s}
                    className={styles.suggestion}
                    onClick={() => { setInput(s); textareaRef.current?.focus() }}
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`${styles.msg} ${styles[msg.role]}`}>
            <div className={styles.msgContent}>{msg.content}</div>
            {msg.sources && msg.sources.length > 0 && (
              <div className={styles.sources}>
                <span className={styles.sourcesLabel}>Sources</span>
                {msg.sources.map((s, j) => (
                  <span key={j} className={styles.sourceTag}>
                    {s.document} <span className={styles.chunkId}>#{s.chunk_id}</span>
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className={`${styles.msg} ${styles.assistant}`}>
            <div className={styles.thinking}>
              <Spinner size="sm" />
              <span>Thinking…</span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <div className={styles.inputBar}>
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Ask a question… (Enter to send, Shift+Enter for new line)"
          rows={1}
          disabled={loading}
        />
        <button
          className={styles.sendBtn}
          onClick={sendMessage}
          disabled={!input.trim() || loading}
        >
          {loading ? <Spinner size="sm" light /> : 'Send'}
        </button>
      </div>
    </div>
  )
}

function BubbleIcon() {
  return (
    <svg width="40" height="40" viewBox="0 0 40 40" fill="none" style={{ margin: '0 auto 12px', display: 'block', opacity: 0.2 }}>
      <path d="M4 8a3 3 0 0 1 3-3h26a3 3 0 0 1 3 3v18a3 3 0 0 1-3 3H13L4 36V8z" stroke="currentColor" strokeWidth="1.5" fill="none" />
      <path d="M12 16h16M12 22h10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    </svg>
  )
}
