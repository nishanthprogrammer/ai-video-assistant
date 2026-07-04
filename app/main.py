import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router as chat_router
from app.routes.videos import router as videos_router

app = FastAPI(title="Video Q&A Assistant")

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(videos_router, prefix="/videos", tags=["videos"])
app.include_router(chat_router, prefix="/videos", tags=["chat"])


@app.get("/")
def home():
    return {"message": "Video Q&A Assistant API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}
