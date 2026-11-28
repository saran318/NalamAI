# NalamAI — Railway + Firebase Hosting Deployment Guide

## 1. Architecture Overview

NalamAI runs as a split cloud deployment with automatic HTTPS on both tiers:

```text
                    PUBLIC INTERNET
                          |
                          v
                  Firebase Hosting
                   React Frontend
                          |
                     HTTPS API
                          |
                          v
               Railway Public HTTPS URL
             (Dynamic $PORT -> Gunicorn)
                          |
                          v
                    Flask Backend
                          |
             +------------+------------+
             |            |            |
          ChatService    RAG       Telegram
             |            |
         Gemini/Groq   ChromaDB
                    (Railway Volume)
```

- **Frontend:** React 19 + Vite + TypeScript hosted on **Firebase Hosting** (`Nalam_Frontend/firebase.json`).
- **Backend:** **Flask** served by **Gunicorn** (`-w 1 --threads 4 -b 0.0.0.0:${PORT:-5000} --timeout 120`) inside Docker (`backend/Dockerfile`) on **Railway** (`railway.toml`).
- **AI & RAG:** Gemini primary + Groq fallback, embedded **ChromaDB** (`data_pipeline/data/chroma_store`, `health_knowledge` collection), and `paraphrase-multilingual-MiniLM-L12-v2` embeddings.
- **No Cloudflare, ngrok, or Tailscale Funnel** is used.

---

## 2. Prerequisites

- **Railway Account & CLI** (or GitHub-connected Railway project).
- **Firebase CLI** (`npm install -g firebase-tools`) and Node.js `>= 20`.
- **API Credentials:** Gemini API keys, Groq API key, and Telegram Bot token.
- **Verified Pre-Built Knowledge Base:** `data_pipeline/data/chroma_store/` (`186` chunks across `31` diseases in `health_knowledge`).

---

## 3. Railway Backend Configuration (`railway.toml` + `backend/Dockerfile`)

`railway.toml` at the repository root configures Railway:

```toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "backend/Dockerfile"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 180
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 5
```

`backend/Dockerfile` highlights:
- Runs as non-root user `nalamai`.
- Binds Gunicorn to Railway's dynamic `$PORT`:
  `CMD ["sh", "-c", "exec gunicorn -w 1 --threads 4 -b 0.0.0.0:${PORT:-5000} --timeout 120 run:app"]`
- Sets `ENV HF_HOME=/home/nalamai/.cache/huggingface` for SentenceTransformer model caching.
- Healthcheck probes `GET /health`, which returns HTTP `200` JSON `{"status": "healthy", "service": "nalamai-backend"}`.

---

## 4. Railway Persistent Volume Configuration (ChromaDB)

ChromaDB runs embedded inside the backend container (never exposed as a public database port).

1. In your Railway service, attach a **Railway Volume** mounted at:
   ```text
   /app/data_pipeline/data/chroma_store
   ```
2. **Important — First-Time Volume Seeding:**
   - Attaching an empty Railway Volume at `/app/data_pipeline/data/chroma_store` overlays the directory baked into the Docker image.
   - On first deploy, seed the volume with the existing `data_pipeline/data/chroma_store/` files (or run `python -m data_pipeline.pipeline.build_index` once inside the Railway shell if starting from an empty volume). **Do not** run destructive resets on an already-populated volume.
3. **Optional HuggingFace Model Cache Volume:**
   - If your Railway plan supports a second volume or you want faster cold starts without re-downloading `paraphrase-multilingual-MiniLM-L12-v2`, mount a cache volume at `/home/nalamai/.cache/huggingface` (`HF_HOME`).

---

## 5. Railway Environment Variables

Configure these variables in the Railway service dashboard (never commit secrets to Git):

```env
# RAG
RAG_TOP_K=5
MOCK_MODE=false

# CORS: exact Firebase Hosting origin(s), comma-separated, no trailing slash
FRONTEND_ORIGINS=https://YOUR_FIREBASE_PROJECT.web.app,https://YOUR_FIREBASE_PROJECT.firebaseapp.com

# Rate limiting & payload size
RATE_LIMIT_ENABLED=true
RATE_LIMIT_CHAT_PER_MINUTE=30
MAX_CONTENT_LENGTH_BYTES=65536

# Trust Railway's reverse proxy hop for real client IP
TRUST_PROXY_COUNT=1

# AI keys (Railway Secrets)
GEMINI_API_KEY_1=your_gemini_api_key_1
GEMINI_API_KEY_2=your_gemini_api_key_2
GEMINI_MODEL=gemini-3.6-flash
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=groq/compound

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_WEBHOOK_SECRET_TOKEN=your_webhook_secret_token
```

Note: Railway automatically injects `PORT` at runtime; do not hardcode `PORT` unless overriding locally.

---

## 6. Deploying the Backend to Railway

1. Create a new Railway project from the repository (or link via `railway link`).
2. Verify `railway.toml` is detected and `backend/Dockerfile` builds cleanly.
3. Attach the persistent volume at `/app/data_pipeline/data/chroma_store`.
4. Set all environment variables from Section 5.
5. Deploy and verify Railway's healthcheck passes on `GET /health`.
6. Copy the generated Railway public HTTPS URL (e.g. `https://your-nalamai-backend.up.railway.app`).

---

## 7. Deploying the Frontend to Firebase Hosting

1. Copy `Nalam_Frontend/.firebaserc.example` to `Nalam_Frontend/.firebaserc` and set your Firebase project ID.
2. Copy `Nalam_Frontend/.env.production.example` to `Nalam_Frontend/.env.production` and set your Railway public HTTPS URL:
   ```env
   VITE_API_BASE_URL=https://your-nalamai-backend.up.railway.app
   VITE_TELEGRAM_BOT_URL=
   ```
   Never place backend secrets (`GEMINI_API_KEY_*`, `GROQ_API_KEY`, `TELEGRAM_BOT_TOKEN`) in any `VITE_*` variable.
3. Build and deploy:
   ```bash
   cd Nalam_Frontend
   npm ci
   npm run lint
   npm run build
   firebase deploy --only hosting
   ```
4. `Nalam_Frontend/firebase.json` serves `dist/`, applies `Cache-Control: no-cache` on `/index.html`, immutable caching on `/assets/**`, and SPA rewrites `** -> /index.html` so direct navigation to `/about`, `/disclaimer`, `/privacy`, `/terms`, `/credits`, `/limits`, `/contact`, `/500`, `/503`, and unknown routes (`404`) works on refresh.

---

## 8. Telegram Bot Integration

- `GET /telegram/info` returns `{ configured, username, url }` for the frontend floating Telegram button and `/contact` page.
- `POST /telegram/webhook` receives Telegram Bot updates; register the Railway HTTPS webhook URL:
  ```bash
  curl -X POST "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook" \
    -d "url=https://your-nalamai-backend.up.railway.app/telegram/webhook" \
    -d "secret_token=<TELEGRAM_WEBHOOK_SECRET_TOKEN>"
  ```

---

## 9. Security Controls Summary

| Control | Implementation |
|---|---|
| **Exact-Origin CORS** | `FRONTEND_ORIGINS` allowlist in `backend/app/config.py` + `backend/app/__init__.py` (no wildcard `*`). |
| **Rate Limiting** | Thread-safe per-IP sliding window (`30 req/min` default) in `backend/app/middleware/rate_limiter.py` returning `429` + `Retry-After`. |
| **Payload Size Limits** | Flask `MAX_CONTENT_LENGTH` (`65,536` bytes / `64 KB` default) returning JSON `413`; chat message max `2,000` chars. |
| **Security Headers** | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Cache-Control: no-store` on `/api/*`. |
| **Safe Error Handling** | JSON error handlers (`404`, `413`, `500`, `503`) and sanitized SSE stream errors; no API keys or stack traces leaked. |
| **Non-Root Container** | `backend/Dockerfile` runs Gunicorn as non-root user `nalamai`. |
| **Private Vector Store** | ChromaDB is embedded inside the container and not exposed on any public port. |

---

## 10. Local Docker Verification

To test the container stack locally with Docker Compose:

```bash
docker compose config
docker compose build
docker compose up -d
```

`docker-compose.yml` sets `PORT=5000` and `HF_HOME=/home/nalamai/.cache/huggingface`, mounts `./data_pipeline/data/chroma_store`, and routes local traffic through `deploy/nginx/nginx.conf`.

---

## 11. Post-Deploy Verification Checklist

```bash
# 1. Health check
curl -i https://your-nalamai-backend.up.railway.app/health

# 2. CORS preflight from Firebase Hosting origin
curl -i -X OPTIONS https://your-nalamai-backend.up.railway.app/api/chat \
  -H "Origin: https://YOUR_FIREBASE_PROJECT.web.app" \
  -H "Access-Control-Request-Method: POST"

# 3. Non-streaming chat
curl -i -X POST https://your-nalamai-backend.up.railway.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What are symptoms of dengue?","lang":"en"}'

# 4. Streaming chat (SSE)
curl -N -X POST https://your-nalamai-backend.up.railway.app/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message":"What are symptoms of dengue?","lang":"en"}'
```

---

## 12. Troubleshooting & Rollback

- **Cold-start healthcheck timeout:** Downloading `paraphrase-multilingual-MiniLM-L12-v2` can take up to ~90s; `railway.toml` sets `healthcheckTimeout = 180`.
- **CORS blocked:** Verify `FRONTEND_ORIGINS` in Railway matches the exact Firebase Hosting URL (no trailing slash).
- **HTTP `429` for all users:** Ensure `TRUST_PROXY_COUNT=1` is set in Railway so `ProxyFix` reads the client's `X-Forwarded-For` IP.
- **Rollback:** Use Railway's deployment rollback in the dashboard for the backend and `firebase hosting:rollback` for the frontend.
