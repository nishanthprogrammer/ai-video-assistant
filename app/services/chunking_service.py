def _word_count(text: str) -> int:
    return len(text.split())


def chunk_segments(
    segments: list[dict],
    max_duration_sec: float = 45,
    max_words: int = 100,
) -> list[dict]:
    if not segments:
        return []

    chunks: list[dict] = []
    current_text_parts: list[str] = []
    current_start: float | None = None
    current_end: float | None = None

    def flush_chunk() -> None:
        nonlocal current_text_parts, current_start, current_end
        if not current_text_parts or current_start is None or current_end is None:
            return
        chunks.append(
            {
                "text": " ".join(current_text_parts).strip(),
                "start_sec": current_start,
                "end_sec": current_end,
                "chunk_index": len(chunks),
            }
        )
        current_text_parts = []
        current_start = None
        current_end = None

    for seg in segments:
        seg_text = seg["text"].strip()
        if not seg_text:
            continue

        if current_start is None:
            current_start = seg["start"]
        current_end = seg["end"]
        current_text_parts.append(seg_text)

        duration = current_end - current_start
        if duration >= max_duration_sec or _word_count(" ".join(current_text_parts)) >= max_words:
            flush_chunk()

    flush_chunk()
    return chunks
