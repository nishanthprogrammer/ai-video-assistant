from typing import Literal

from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    video_id: str
    status: Literal["processing", "ready", "failed"]


class VideoStatusResponse(BaseModel):
    video_id: str
    status: Literal["processing", "ready", "failed"]
    chunk_count: int | None = None
    error: str | None = None


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)


class SourceChunk(BaseModel):
    start_sec: float
    end_sec: float
    text: str
    label: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
