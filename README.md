# Video Q&A Assistant

A full-stack RAG application that lets users upload a lecture video, ask questions about it, and receive grounded answers with **clickable timestamp citations** that jump the video player to the exact moment.

## Features

- Upload a single lecture video (MP4, WebM, MOV)
- Automatic pipeline: FFmpeg audio extraction → Whisper transcription → timestamp chunking → FAISS indexing
- Chat interface with semantic retrieval over transcript embeddings
- LLM answers grounded in retrieved chunks (Gemini primary, Groq fallback)
- Clickable timestamp chips seek the video player instantly

## Architecture

```mermaid
flowchart TB
    subgraph frontend [React Frontend]
        Upload[UploadVideo]
        Player[VideoPlayer]
        Chat[ChatPanel]
    end

    subgraph backend [FastAPI Backend]
        UploadAPI["POST /videos/upload"]
        StatusAPI["GET /videos/{id}/status"]
        ChatAPI["POST /videos/{id}/chat"]
        Pipeline[ProcessingPipeline]
    end

    subgraph pipeline [Processing Pipeline]
        FFmpeg[FFmpeg extract audio]
        Whisper[Whisper transcribe segments]
        Chunk[Timestamp chunking]
        Embed[SentenceTransformers embed]
        FAISS[FAISS index plus metadata JSON]
    end

    subgraph llm [Free LLM API]
        Gemini[Gemini or Groq]
    end

    Upload --> UploadAPI
    UploadAPI --> Pipeline
    Pipeline --> FFmpeg --> Whisper --> Chunk --> Embed --> FAISS
    Chat --> ChatAPI
    ChatAPI --> FAISS
    ChatAPI --> Gemini
    ChatAPI --> Chat
    Player --> Chat
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI, Uvicorn |
| Transcription | OpenAI Whisper (local) |
| Embeddings | SentenceTransformers (`all-MiniLM-L6-v2`) |
| Vector search | FAISS |
| LLM | Google Gemini (primary) / Groq (fallback) |
| Frontend | React, TypeScript, Vite |
| Media | FFmpeg |

## Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg installed and available on `PATH`
- Free API key from [Google AI Studio](https://aistudio.google.com) and/or [Groq Console](https://console.groq.com)

## Setup

### 1. Backend

```bash
cd ai-course-assistant
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

Copy environment variables:

```bash
copy .env.example .env
```

Edit `.env` and add at least one LLM key:

```
GEMINI_API_KEY=your_key_here
GROQ_API_KEY=your_fallback_key_here
WHISPER_MODEL=small
```

Start the API:

```powershell
.\start-backend.ps1
```

Or manually:

```powershell
.venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Vite proxies API calls to `localhost:8000`.

## Live demo (Vercel + ngrok)

1. Deploy `frontend/` to Vercel with `VITE_API_URL` set to your ngrok HTTPS URL.
2. Add your Vercel URL to `CORS_ORIGINS` in `.env`.
3. Before each demo: run `.\start-backend.ps1` and `ngrok http 8000`.

See [DEPLOY.md](DEPLOY.md) for full steps.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/videos/upload` | Upload video and run processing pipeline |
| `GET` | `/videos/{id}/status` | Check processing status |
| `GET` | `/videos/{id}/stream` | Stream uploaded video |
| `POST` | `/videos/{id}/chat` | Ask a question about the video |

### Chat request example

```json
{
  "question": "What is gradient descent?"
}
```

### Chat response example

```json
{
  "answer": "Gradient descent updates model weights...",
  "sources": [
    {
      "start_sec": 134.0,
      "end_sec": 168.0,
      "text": "Gradient descent updates weights...",
      "label": "02:14 - 02:48"
    }
  ]
}
```

## Project Structure

```
ai-course-assistant/
├── app/
│   ├── main.py                 # FastAPI app + CORS
│   ├── config.py               # Environment config
│   ├── models/schemas.py       # Pydantic models
│   ├── routes/
│   │   ├── videos.py           # Upload, status, stream
│   │   └── chat.py             # RAG chat endpoint
│   ├── services/
│   │   ├── pipeline_service.py # Orchestrates processing
│   │   ├── transcription_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── vector_db_service.py
│   │   ├── storage_service.py
│   │   ├── llm_service.py
│   │   └── rag_service.py
│   └── utils/
├── frontend/                   # React UI
├── data/                       # Per-video storage (gitignored)
└── requirements.txt
```

## Demo Tips

- Use short lecture clips (5–15 minutes) for faster Whisper processing during demos
- Pre-process 2–3 sample videos before interviews so you can chat immediately
- `WHISPER_MODEL=small` is recommended for development; use `medium` for final demos if your machine handles it

## Resume Bullet Points

- Built a **RAG pipeline** (Whisper → timestamp chunking → FAISS → Gemini) for video Q&A with **clickable timestamp citations**
- Developed **FastAPI** backend and **React** frontend for upload, processing, and chat over lecture videos
- Implemented **semantic retrieval** over transcript embeddings to ground LLM answers and reduce hallucination

## License

MIT
