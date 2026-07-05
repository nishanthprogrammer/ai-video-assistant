from app.config import GEMINI_API_KEY, GROQ_API_KEY
from app.utils.time_utils import format_timestamp_range


def _format_excerpts(chunks: list[dict]) -> str:
    excerpts = []
    for chunk in chunks:
        label = format_timestamp_range(chunk["start_sec"], chunk["end_sec"])
        excerpts.append(f"[{label}] {chunk['text']}")
    return "\n".join(excerpts)


def _build_prompt(question: str, chunks: list[dict]) -> str:
    context = _format_excerpts(chunks)
    return f"""You are a helpful tutor. Answer ONLY using the transcript excerpts below.
If the answer is not in the excerpts, say "I couldn't find that in this video."
Always mention the timestamp range where the answer appears.

Transcript excerpts:
{context}

Question: {question}

Answer:"""


def _build_summary_prompt(question: str, chunks: list[dict]) -> str:
    context = _format_excerpts(chunks)
    return f"""You are a helpful tutor. Summarise the main topics covered in the video using ONLY the transcript excerpts below.
Organise your answer as clear bullet points or short paragraphs.
Mention key timestamp ranges where major topics are introduced.
If the excerpts are insufficient, summarise only what is present.

Transcript excerpts:
{context}

Question: {question}

Summary:"""


def _generate_with_gemini(prompt: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.0-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


def _generate_with_groq(prompt: str) -> str:
    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def generate_answer(question: str, chunks: list[dict], *, is_summary: bool = False) -> str:
    prompt = (
        _build_summary_prompt(question, chunks)
        if is_summary
        else _build_prompt(question, chunks)
    )

    errors: list[str] = []

    if GEMINI_API_KEY:
        try:
            return _generate_with_gemini(prompt)
        except Exception as exc:
            errors.append(f"Gemini: {exc}")

    if GROQ_API_KEY:
        try:
            return _generate_with_groq(prompt)
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Groq package is not installed in the Python running uvicorn. "
                "Stop the server, activate .venv, run pip install groq, then restart "
                "(or use .\\start-backend.ps1)."
            ) from exc
        except Exception as exc:
            errors.append(f"Groq: {exc}")

    if errors:
        raise RuntimeError("LLM request failed. " + " | ".join(errors))

    raise RuntimeError(
        "No LLM API key configured. Set GEMINI_API_KEY or GROQ_API_KEY in .env"
    )
