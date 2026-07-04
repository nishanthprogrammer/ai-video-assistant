import json
import os
from typing import Literal

import faiss
import numpy as np

from app.config import DATA_DIR


def get_video_dir(video_id: str) -> str:
    return str(DATA_DIR / video_id)


def write_status(
    video_id: str,
    status: Literal["processing", "ready", "failed"],
    error: str | None = None,
    chunk_count: int | None = None,
) -> None:
    video_dir = get_video_dir(video_id)
    os.makedirs(video_dir, exist_ok=True)
    payload: dict = {"status": status}
    if error:
        payload["error"] = error
    if chunk_count is not None:
        payload["chunk_count"] = chunk_count

    with open(os.path.join(video_dir, "status.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def read_status(video_id: str) -> dict:
    status_path = os.path.join(get_video_dir(video_id), "status.json")
    if not os.path.exists(status_path):
        return {"status": "processing"}

    with open(status_path, encoding="utf-8") as f:
        return json.load(f)


def save_video_index(video_id: str, index: faiss.IndexFlatL2, chunks: list[dict]) -> None:
    video_dir = get_video_dir(video_id)
    os.makedirs(video_dir, exist_ok=True)
    faiss.write_index(index, os.path.join(video_dir, "index.faiss"))

    with open(os.path.join(video_dir, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2)


def load_video_index(video_id: str) -> tuple[faiss.IndexFlatL2, list[dict]]:
    video_dir = get_video_dir(video_id)
    index_path = os.path.join(video_dir, "index.faiss")
    chunks_path = os.path.join(video_dir, "chunks.json")

    if not os.path.exists(index_path) or not os.path.exists(chunks_path):
        raise FileNotFoundError(f"Index not found for video {video_id}")

    index = faiss.read_index(index_path)
    with open(chunks_path, encoding="utf-8") as f:
        chunks = json.load(f)

    return index, chunks


def video_file_path(video_id: str) -> str:
    return os.path.join(get_video_dir(video_id), "video.mp4")
