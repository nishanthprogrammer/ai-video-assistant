from app.config import MAX_DISTANCE_THRESHOLD, RETRIEVAL_TOP_K, SUMMARY_CHUNK_COUNT
from app.models.schemas import ChatResponse, SourceChunk
from app.services.embedding_service import get_embedding
from app.services.llm_service import generate_answer
from app.services.storage_service import load_video_index, read_status
from app.services.vector_db_service import search_index, select_spread_chunks
from app.utils.query_utils import is_summary_question
from app.utils.time_utils import format_timestamp_range


def _to_sources(chunks: list[dict]) -> list[SourceChunk]:
    return [
        SourceChunk(
            start_sec=chunk["start_sec"],
            end_sec=chunk["end_sec"],
            text=chunk["text"],
            label=format_timestamp_range(chunk["start_sec"], chunk["end_sec"]),
        )
        for chunk in chunks
    ]


def chat_with_video(video_id: str, question: str) -> ChatResponse:
    status = read_status(video_id)
    if status.get("status") != "ready":
        raise ValueError("Video is not ready for chat yet")

    index, chunks = load_video_index(video_id)
    if not chunks:
        return ChatResponse(
            answer="I couldn't find that in this video.",
            sources=[],
        )

    if is_summary_question(question):
        relevant_chunks = select_spread_chunks(chunks, SUMMARY_CHUNK_COUNT)
        answer = generate_answer(question, relevant_chunks, is_summary=True)
        return ChatResponse(answer=answer, sources=_to_sources(relevant_chunks))

    query_embedding = get_embedding(question)
    results = search_index(chunks, index, query_embedding, k=RETRIEVAL_TOP_K)

    if not results:
        return ChatResponse(
            answer="I couldn't find that in this video.",
            sources=[],
        )

    best_distance = results[0][1]
    if best_distance > MAX_DISTANCE_THRESHOLD:
        return ChatResponse(
            answer="I couldn't find that in this video.",
            sources=[],
        )

    relevant_chunks = [chunk for chunk, _ in results]
    answer = generate_answer(question, relevant_chunks)

    return ChatResponse(answer=answer, sources=_to_sources(relevant_chunks))
