import { useState, useCallback } from 'react'
import { getDocuments, uploadDocument as apiUpload, deleteDocument as apiDeleteDocument } from '../api/client'

export function useDocuments() {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const fetchDocuments = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const data = await getDocuments()
      setDocuments(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  const uploadDocument = useCallback(async (file) => {
    const data = await apiUpload(file)
    await fetchDocuments()
    return data
  }, [fetchDocuments])

  const deleteDocument = useCallback(async (documentId) => {
    await apiDeleteDocument(documentId)
    await fetchDocuments()
  }, [fetchDocuments])

  return { documents, loading, error, fetchDocuments, uploadDocument, deleteDocument }
}
