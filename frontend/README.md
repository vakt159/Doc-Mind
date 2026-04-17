# DocMind — Frontend

React + Vite frontend for the DocMind FastAPI document analysis service.

## Prerequisites

- Node.js 18+
- Your FastAPI backend running on `http://localhost:8000`

## Setup

```bash
# 1. Install dependencies
npm install

# 2. Copy env file and set your backend URL
cp .env.example .env
# Edit VITE_API_BASE_URL if your backend runs on a different port

# 3. Start the dev server
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## FastAPI CORS Setup

Add this to your FastAPI `main.py` so the frontend can talk to the backend:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For production, replace `http://localhost:5173` with your deployed frontend URL.

## Project Structure

```
src/
├── api/
│   └── client.js          # All API calls (auth, documents, ask, summary)
├── hooks/
│   ├── useAuth.js          # Auth state + login/signup/logout
│   └── useDocuments.js     # Document list + upload
├── components/
│   ├── Sidebar.jsx         # Nav sidebar
│   ├── UploadModal.jsx     # File upload modal
│   └── UI.jsx              # Shared: Spinner, ErrorBox, StatusPill, Badge
├── pages/
│   ├── AuthPage.jsx        # Login / signup
│   ├── DocumentsPage.jsx   # Document library + summary panel
│   └── AskPage.jsx         # Chat Q&A interface
├── App.jsx                 # Root with routing
├── main.jsx                # Entry point
└── index.css               # Global CSS variables + resets
```

## API Endpoints Used

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/auth/signup` | Register new user |
| POST | `/api/v1/auth/login` | Login, returns JWT |
| GET | `/documents` | List all documents |
| POST | `/documents` | Upload document (multipart) |
| GET | `/summary?document_id=<uuid>` | Get document summary |
| POST | `/ask` | Ask a question, optionally scoped to document IDs |

## Build for Production

```bash
npm run build
# Output is in /dist — deploy to any static host (Netlify, Vercel, nginx, etc.)
```
