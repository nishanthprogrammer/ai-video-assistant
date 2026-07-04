# Deploy Option B: Vercel (frontend) + Render (backend)

Code in this repo is ready for deployment. Complete the manual steps below.

## Your manual checklist

### 1. Push to GitHub

```powershell
cd d:\SDE\ai-course-assistant
git add .
git commit -m "Prepare Render + Vercel deployment"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

Do not commit `.env` or `data/`.

---

### 2. Deploy backend on Render

1. Go to [https://dashboard.render.com](https://dashboard.render.com) and sign in with GitHub.
2. **New +** → **Web Service** → select your repository.
3. Settings:
   - **Name:** `video-qa-api` (or any name)
   - **Region:** Singapore (or closest to you)
   - **Branch:** `main`
   - **Root Directory:** leave empty
   - **Runtime:** **Docker**
   - **Instance Type:** **Free**
4. **Environment** → add variables:

   | Key | Value |
   |-----|-------|
   | `GEMINI_API_KEY` | your Gemini key |
   | `GROQ_API_KEY` | your Groq key |
   | `WHISPER_MODEL` | `small` |
   | `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` |

   Update `CORS_ORIGINS` again after Vercel deploy (step 3).

5. Click **Create Web Service** and wait for the build (10–20 min first time).
6. Copy your backend URL, e.g. `https://video-qa-api.onrender.com`
7. Test in browser:
   - `https://YOUR-SERVICE.onrender.com/` → JSON health message
   - `https://YOUR-SERVICE.onrender.com/docs` → Swagger UI

---

### 3. Deploy frontend on Vercel

1. Go to [https://vercel.com/new](https://vercel.com/new) and import the same GitHub repo.
2. Settings:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. **Environment Variables:**

   | Key | Value |
   |-----|-------|
   | `VITE_API_URL` | `https://YOUR-SERVICE.onrender.com` |

   No trailing slash.

4. Click **Deploy**.
5. Copy your frontend URL, e.g. `https://your-app.vercel.app`

---

### 4. Connect frontend and backend (CORS)

1. Render dashboard → your web service → **Environment**
2. Update `CORS_ORIGINS`:

   ```
   https://your-app.vercel.app,http://localhost:5173,http://127.0.0.1:5173
   ```

3. Save (Render redeploys automatically).

If you change `VITE_API_URL` on Vercel, click **Redeploy** on Vercel (env is baked at build time).

---

### 5. Live test

1. Open your **Vercel URL** (not localhost).
2. Upload a **short video (3–5 minutes)** — Render free tier is slow and may timeout on long videos.
3. Wait for processing (check Render **Logs** tab).
4. Ask a question and click a timestamp chip.

---

## Render free tier limits

- 512 MB RAM — use `WHISPER_MODEL=small`
- Cold start ~30–60 s after idle
- `data/` is ephemeral — uploads may be lost on redeploy
- Long videos may timeout during upload/processing

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| CORS error in browser | Add exact Vercel URL to `CORS_ORIGINS` on Render |
| API calls go to wrong host | Set `VITE_API_URL` on Vercel and redeploy |
| `failed to fetch` on upload | Set `VITE_API_URL` on Vercel and redeploy; add exact Vercel URL to `CORS_ORIGINS` on Render; open `https://YOUR-SERVICE.onrender.com/health` in browser |
| 502 / timeout on upload | Upload returns immediately; processing runs in background — poll status in UI. Use a shorter video if Render OOMs; check Render logs |
| Chat LLM error | Verify `GEMINI_API_KEY` / `GROQ_API_KEY` on Render |
