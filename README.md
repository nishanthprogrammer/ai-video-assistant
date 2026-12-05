# Video Q&A Assistant

An AI-powered full-stack RAG (Retrieval-Augmented Generation) web app that lets you upload a lecture or tutorial video, ask questions in natural language, and get grounded answers with **clickable timestamp citations** that jump the video player straight to the relevant moment.

---

## What It Does

1. **Upload a Video** — Accepts `MP4`, `WebM`, and `MOV` files from the web UI.
2. **Automatic Processing Pipeline** — Extracts audio with **FFmpeg**, transcribes it with local **OpenAI Whisper**, splits the transcript into timestamped chunks, generates embeddings with **SentenceTransformers**, and indexes them in **FAISS**.
3. **Grounded AI Chat** — Retrieves the most relevant transcript segments for your question (or spreads chunks across the video for summaries) and generates an answer using **Google Gemini (`gemini-3.8-flash` via the Interactions API)**, with **Groq (`llama-3.3-70b-versatile`)** as an optional fallback.
4. **Instant Video Seeking** — Click any timestamp chip in the answer to jump the video player to that exact moment.

```mermaid
flowchart LR
    UI["React UI (Upload / Player / Chat)"] --> API["FastAPI Backend"]
    API --> Pipeline["FFmpeg → Whisper → Chunking → Embeddings → FAISS"]
    API --> Search["FAISS Semantic Search"]
    Search --> LLM["Gemini 3.8 Flash (Interactions API) / Groq"]
    LLM --> UI
```

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 19, TypeScript, Vite |
| **Backend** | FastAPI, Uvicorn |
| **Media & Transcription** | FFmpeg, OpenAI Whisper (local) |
| **Embeddings & Vector DB** | SentenceTransformers (`all-MiniLM-L6-v2`), FAISS |
| **LLM** | Google Gemini (`google-genai` Interactions API, `gemini-3.8-flash`), Groq fallback (`llama-3.3-70b-versatile`) |

---

## Prerequisites

Before you start, make sure you have:

- **Git** — [git-scm.com](https://git-scm.com)
- **Python 3.10+** — [python.org](https://www.python.org)
- **Node.js 18+** — [nodejs.org](https://nodejs.org)
- **FFmpeg** installed and added to your system `PATH` — [ffmpeg.org](https://ffmpeg.org)
- At least one free API key:
  - **Gemini API Key** (Primary) from [Google AI Studio](https://aistudio.google.com)
  - **Groq API Key** (Optional fallback) from [Groq Console](https://console.groq.com)

---

## Getting Started (Step-by-Step)

### 1. Clone the Repository

```bash
git clone https://github.com/nishanthprogrammer/ai-video-assistant.git
cd ai-video-assistant
```

### 2. Set Up the Backend

Create a Python virtual environment and install dependencies:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and add your API key(s):

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here   # optional fallback (leave blank if unused)
GEMINI_MODEL=gemini-3.8-flash
GROQ_MODEL=llama-3.3-70b-versatile
WHISPER_MODEL=small
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the backend server (keep this terminal open):

```powershell
# Windows (recommended)
.\start-backend.ps1

# Or manually (Windows / macOS / Linux)
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

You can verify it's running by visiting `http://localhost:8000/health` (`{"status":"ok"}`).

### 3. Set Up the Frontend

Open a **second terminal** in the project root:

```bash
cd frontend
npm install
npm run dev
```

### 4. Use the App

1. Open [http://localhost:5173](http://localhost:5173) in your browser. *(Vite automatically proxies `/videos` requests to `http://127.0.0.1:8000`.)*
2. Upload a short video (5–15 min clips process fastest on CPU).
3. Wait for status to change from `processing` to `ready`, then ask questions in the chat panel and click any timestamp badge to jump the player.

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | — | Primary LLM API key (Google AI Studio) |
| `GROQ_API_KEY` | — | Optional fallback LLM API key (Groq Console) |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Gemini model ID used with the Interactions API |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq fallback model ID |
| `WHISPER_MODEL` | `small` | Local Whisper model size (`tiny`, `base`, `small`, `medium`) |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed frontend URLs |

---

## Deploying Live (Vercel + ngrok)

To host the frontend on **Vercel** while running the GPU/CPU-heavy Whisper & FAISS backend locally:

1. Deploy `frontend/` to Vercel and set `VITE_API_URL` to your HTTPS ngrok URL (no trailing slash).
2. Add your Vercel URL to `CORS_ORIGINS` in `.env`.
3. Run `.\start-backend.ps1` and `ngrok http 8000`.

See [DEPLOY.md](DEPLOY.md) for the complete deployment and troubleshooting guide.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check (`{"status": "ok"}`) |
| `POST` | `/videos/upload` | Upload a video and start background processing |
| `GET` | `/videos/{id}/status` | Poll processing status (`processing`, `ready`, `failed`) |
| `GET` | `/videos/{id}/stream` | Stream the uploaded video |
| `POST` | `/videos/{id}/chat` | Ask a question (`{"question": "..."}`) and receive `answer` + `sources` |

---

## Project Structure

```text
ai-video-assistant/
├── app/
│   ├── main.py                  # FastAPI app, CORS, router registration
│   ├── config.py                # Environment & RAG/LLM configuration
│   ├── models/schemas.py        # Pydantic request/response schemas
│   ├── routes/
│   │   ├── videos.py            # Upload, status, and stream endpoints
│   │   └── chat.py              # Video Q&A chat endpoint
│   ├── services/
│   │   ├── pipeline_service.py  # Orchestrates audio → transcript → FAISS
│   │   ├── ffmpeg_service.py    # Audio extraction
│   │   ├── transcription_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── vector_db_service.py
│   │   ├── storage_service.py
│   │   ├── llm_service.py       # Gemini Interactions API + Groq fallback
│   │   └── rag_service.py       # Retrieval + prompt orchestration
│   └── utils/                   # File, query, and timestamp helpers
├── frontend/                    # React + TypeScript + Vite UI
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
├── start-backend.ps1            # Windows backend launcher
└── DEPLOY.md                    # Vercel + ngrok deployment guide
```

---

## License

MIT
