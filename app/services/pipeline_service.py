import os

from app.config import MAX_CHUNK_DURATION_SEC, MAX_CHUNK_WORDS
from app.services.chunking_service import chunk_segments
from app.services.embedding_service import embed_chunks
from app.services.ffmpeg_service import convert_to_mp3
from app.services.storage_service import (
    save_video_index,
    video_file_path,
    write_status,
)
from app.services.transcription_service import transcribe_audio
from app.services.vector_db_service import create_index


def process_video(video_id: str) -> dict:
    write_status(video_id, "processing")

    try:
        video_path = video_file_path(video_id)
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found for {video_id}")

        video_dir = os.path.dirname(video_path)
        audio_path = convert_to_mp3(video_path)
        segments = transcribe_audio(audio_path, output_dir=video_dir)
        chunks = chunk_segments(
            segments,
            max_duration_sec=MAX_CHUNK_DURATION_SEC,
            max_words=MAX_CHUNK_WORDS,
        )

        if not chunks:
            raise ValueError("No transcript chunks were generated from the video")

        embeddings = embed_chunks([chunk["text"] for chunk in chunks])
        index = create_index(embeddings)
        save_video_index(video_id, index, chunks)
        write_status(video_id, "ready", chunk_count=len(chunks))

        return {"status": "ready", "chunk_count": len(chunks)}
    except Exception as exc:
        write_status(video_id, "failed", error=str(exc))
        raise
