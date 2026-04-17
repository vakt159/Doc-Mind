from fastapi import FastAPI
from src.routers.document_router import router as document_router
from src.routers.auth import router as auth_router
from src.core import logger
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.include_router(auth_router)
app.include_router(document_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)