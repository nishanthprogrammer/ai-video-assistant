# Deploy: Vercel (frontend) + laptop backend + ngrok

## Architecture

```text
Browser → https://your-app.vercel.app
       → https://xxxx.ngrok-free.app/videos/...
       → laptop: uvicorn :8000
```

Frontend is always online. Backend runs on your laptop when you demo.

---

## One-time setup

### 1. Frontend on Vercel

1. Push repo to GitHub (do not commit `.env` or `data/`).
2. [vercel.com](https://vercel.com) → import repo.
3. **Root Directory:** `frontend`
4. **Environment variable:**

   | Key | Value |
   |-----|-------|
   | `VITE_API_URL` | `https://YOUR-NGROK-URL.ngrok-free.app` |

   No trailing slash. Update and redeploy when ngrok URL changes.

### 2. Backend on laptop

```powershell
cd d:\SDE\ai-course-assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=...
GROQ_API_KEY=...
WHISPER_MODEL=small
CORS_ORIGINS=https://your-app.vercel.app,http://localhost:5173,http://127.0.0.1:5173
```

Install [ngrok](https://ngrok.com) and add your authtoken:

```powershell
ngrok config add-authtoken YOUR_TOKEN
```

---

## Every demo

**Terminal 1 — backend:**

```powershell
.\start-backend.ps1
```

**Terminal 2 — tunnel:**

```powershell
ngrok http 8000
```

If ngrok URL changed → update `VITE_API_URL` on Vercel → **Redeploy**.

---

## Local development (no ngrok)

**Terminal 1:** `.\start-backend.ps1`

**Terminal 2:**

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173` — Vite proxies `/videos` to `localhost:8000`.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| CORS error | Add exact Vercel URL to `CORS_ORIGINS`; restart backend |
| `failed to fetch` | Backend or ngrok not running; wrong `VITE_API_URL`; redeploy Vercel |
| Groq not installed | Use `.\start-backend.ps1` (runs `.venv` uvicorn) |
| ngrok URL changed | Update Vercel env + redeploy |

Test backend: `https://YOUR-NGROK-URL.ngrok-free.app/health` → `{"status":"ok"}`
