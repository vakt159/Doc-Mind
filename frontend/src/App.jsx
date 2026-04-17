import React, { useEffect } from 'react'
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from './hooks/useAuth'
import { useDocuments } from './hooks/useDocuments'
import Sidebar from './components/Sidebar'
import AuthPage from './pages/AuthPage'
import DocumentsPage from './pages/DocumentsPage'
import AskPage from './pages/AskPage'
import styles from './App.module.css'

export default function App() {
  const { user, isAuthenticated, login, signup, logout } = useAuth()
  const { documents, loading, error, fetchDocuments, uploadDocument, deleteDocument } = useDocuments()
  const navigate = useNavigate()
  const [preDoc, setPreDoc] = React.useState(null)

  useEffect(() => {
    if (isAuthenticated) fetchDocuments()
  }, [isAuthenticated])

  if (!isAuthenticated) {
    return <AuthPage onLogin={login} onSignup={signup} />
  }

  const handleAsk = (doc) => {
    setPreDoc(doc)
    navigate('/ask')
  }

  return (
    <div className={styles.shell}>
      <Sidebar
        user={user}
        docCount={documents.length}
        onLogout={logout}
      />
      <main className={styles.main}>
        <Routes>
          <Route path="/" element={<Navigate to="/documents" replace />} />
          <Route
            path="/documents"
            element={
              <DocumentsPage
                documents={documents}
                loading={loading}
                error={error}
                fetchDocuments={fetchDocuments}
                uploadDocument={uploadDocument}
                deleteDocument={deleteDocument}
                onAsk={handleAsk}
              />
            }
          />
          <Route
            path="/ask"
            element={
              <AskPage
                documents={documents}
                preDoc={preDoc}
              />
            }
          />
          <Route path="*" element={<Navigate to="/documents" replace />} />
        </Routes>
      </main>
    </div>
  )
}
