# Deploy Guide: Vercel (Frontend) + Local Backend (ngrok)

## Architecture

```text
Browser → https://your-app.vercel.app (Vercel)
        → https://xxxx.ngrok-free.app/videos/... (ngrok tunnel)
        → http://localhost:8000 (FastAPI + Whisper + FAISS + FFmpeg)
```

The React frontend stays online 24/7 on **Vercel**, while the heavy ML/media backend (FFmpeg, OpenAI Whisper, SentenceTransformers, FAISS, and local `data/` storage) runs on your machine during demos and is exposed securely over HTTPS using **ngrok**.

> The frontend ([client.ts](frontend/src/api/client.ts)) automatically sends the `ngrok-skip-browser-warning` header and streams video safely when `VITE_API_URL` points to an ngrok URL.

---

## Prerequisites

- Backend works locally (see [README.md](README.md)) with **Python 3.10+**, **FFmpeg** on `PATH`, and `.venv` installed
- A [GitHub](https://github.com) account with this repository pushed (ensure `.env` and `data/` stay gitignored)
- A free [Vercel](https://vercel.com) account
- A free [ngrok](https://ngrok.com) account and CLI installed

---

## One-Time Setup

### 1. Configure Your Local Backend

If you haven't set up the backend yet:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` with your API key(s) and model settings:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here   # optional fallback (leave blank if unused)
GEMINI_MODEL=gemini-3.8-flash
GROQ_MODEL=llama-3.3-70b-versatile
WHISPER_MODEL=small

# Update with your exact Vercel URL once deployed (comma-separated, no trailing slashes)
CORS_ORIGINS=https://your-app.vercel.app,http://localhost:5173,http://127.0.0.1:5173
```

### 2. Configure ngrok

Authenticate the ngrok CLI once:

```powershell
ngrok config add-authtoken YOUR_NGROK_AUTHTOKEN
```

### 3. Deploy Frontend to Vercel

1. Go to [vercel.com](https://vercel.com) → **Add New Project** → import your GitHub repository.
2. Set **Root Directory** to `frontend` *(Vercel uses [frontend/vercel.json](frontend/vercel.json) automatically)*.
3. Add the environment variable:

   | Key | Value |
   |-----|-------|
   | `VITE_API_URL` | `https://YOUR-NGROK-URL.ngrok-free.app` *(no trailing slash)* |

4. Click **Deploy**.
5. Copy your live Vercel URL (e.g., `https://your-app.vercel.app`), add it to `CORS_ORIGINS` in your local `.env`, and restart the backend if it's already running.

---

## Running a Live Demo

**Terminal 1 — Start the FastAPI backend:**
```powershell
.\start-backend.ps1
```

**Terminal 2 — Start the ngrok HTTPS tunnel:**
```powershell
ngrok http 8000
```

> **If your ngrok URL changed:** Update `VITE_API_URL` in Vercel (**Settings → Environment Variables**) and trigger a **Redeploy** so the new URL is baked into the frontend build. *(Tip: Free ngrok accounts can claim one static domain in the ngrok dashboard so you don't have to update Vercel each time.)*

**Quick health check:**  
Open `https://YOUR-NGROK-URL.ngrok-free.app/health` in your browser — it should return:
```json
{"status":"ok"}
```

---

## Optional: 24/7 Cloud Hosting

If you want the backend online without keeping your PC on, deploy the Python backend to a VM or container host (e.g., AWS EC2, Railway, Render, Fly.io) with:
- **FFmpeg** installed in the environment/container
- **~2–4 GB+ RAM** (for Whisper + `all-MiniLM-L6-v2` + PyTorch)
- **Persistent storage** mounted for `data/`
- The same `.env` variables (`GEMINI_API_KEY`, `GEMINI_MODEL`, `GROQ_API_KEY`, `GROQ_MODEL`, `WHISPER_MODEL`, `CORS_ORIGINS`)

Then point Vercel's `VITE_API_URL` to your cloud backend's HTTPS URL.

---

## Troubleshooting

| Issue | Cause & Fix |
|-------|-------------|
| **CORS error in browser** | Ensure your exact Vercel URL (`https://...`, no trailing slash) is in `CORS_ORIGINS` in `.env`, then restart `.\start-backend.ps1`. |
| **`Network error` / `Failed to fetch`** | Backend or ngrok isn't running, `VITE_API_URL` has a trailing slash or old ngrok URL, or Vercel wasn't redeployed after changing `VITE_API_URL`. |
| **`401` / `404` / `503` LLM error on chat** | Check `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.8-flash`, and `GROQ_API_KEY` in `.env`. Clear `GROQ_API_KEY=` if unused, then restart the backend. |
| **Missing package error (`google-genai`, `groq`, etc.)** | Always run `.\start-backend.ps1` (or `.venv\Scripts\uvicorn.exe`) so it uses `.venv` instead of global Python. |
