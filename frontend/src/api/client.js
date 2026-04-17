const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

function getToken() {
  return localStorage.getItem('token')
}

async function request(path, options = {}) {
  const token = getToken()

  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  }

  // Let browser set Content-Type for FormData (multipart boundary)
  if (options.body instanceof FormData) {
    delete headers['Content-Type']
  }

  const res = await fetch(`${BASE_URL}${path}`, { ...options, headers })

  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }

  const text = await res.text()
  if (!text) return null

  try {
    return JSON.parse(text)
  } catch {
    return text
  }
}

// ── Auth ──────────────────────────────────────────────
export function signup(email, password) {
  return request('/api/v1/auth/signup', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export function login(email, password) {
  return request('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

// ── Documents ─────────────────────────────────────────
export function getDocuments() {
  return request('/api/v1/documents')
}

export function uploadDocument(file) {
  const form = new FormData()
  form.append('file', file)
  return request('/api/v1/documents', { method: 'POST', body: form })
}

export function deleteDocument(documentId) {
  return request(`/api/v1/documents/${documentId}`, { method: 'DELETE' })
}

// ── Summary ───────────────────────────────────────────
export function getSummary(documentId) {
  return request(`/api/v1/summary?document_id=${documentId}`)
}

// ── Ask ───────────────────────────────────────────────
export function ask(question, documentIds = null) {
  const body = { question }
  if (documentIds && documentIds.length > 0) {
    body.document_ids = documentIds
  }
  return request('/api/v1/ask', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}
