import numpy as np
import faiss


def create_index(embeddings: list[list[float]]) -> faiss.IndexFlatL2:
    if not embeddings:
        raise ValueError("Cannot create index from empty embeddings")

    dimension = len(embeddings[0])
    index = faiss.IndexFlatL2(dimension)
    vectors = np.array(embeddings).astype("float32")
    index.add(vectors)
    return index


def search_index(
    chunks: list[dict],
    index: faiss.IndexFlatL2,
    query_embedding: list[float],
    k: int = 5,
) -> list[tuple[dict, float]]:
    if not chunks:
        return []

    k = min(k, len(chunks))
    query_vector = np.array([query_embedding]).astype("float32")
    distances, indices = index.search(query_vector, k)

    results: list[tuple[dict, float]] = []
    for idx, distance in zip(indices[0], distances[0]):
        if idx < 0:
            continue
        results.append((chunks[idx], float(distance)))

    return results


def select_spread_chunks(chunks: list[dict], count: int) -> list[dict]:
    if not chunks:
        return []

    if len(chunks) <= count:
        return chunks

    last_index = len(chunks) - 1
    step = last_index / (count - 1)
    selected: list[dict] = []
    seen_indices: set[int] = set()

    for i in range(count):
        index = round(i * step)
        if index in seen_indices:
            continue
        seen_indices.add(index)
        selected.append(chunks[index])

    return selected
