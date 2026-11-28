# NalamAI — Northflank + Firebase Hosting Deployment Guide

## 1. Architecture Overview

NalamAI runs as a split cloud deployment with managed HTTPS on both tiers:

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
              Northflank Public HTTPS URL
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
                  (Northflank Volume)
```

- **Frontend:** React 19 + Vite + TypeScript + Tailwind CSS 4 hosted on **Firebase Hosting** (`Nalam_Frontend/firebase.json`).
- **Backend:** **Flask** served by **Gunicorn** (`-w 1 --threads 4 -b 0.0.0.0:${PORT:-5000} --timeout 120`) inside Docker (`backend/Dockerfile`) on **Northflank**.
- **AI & RAG:** Gemini primary + Groq fallback, embedded **ChromaDB** (`data_pipeline/data/chroma_store`, `health_knowledge` collection), and `paraphrase-multilingual-MiniLM-L12-v2` embeddings.
- **Preserved Routes:** `/health`, `/api/chat`, `/api/chat/stream` (SSE), `/telegram/info`, `/telegram/webhook`.

*(Note: Railway-specific configuration `railway.toml` was removed when migrating to Northflank; `docker-compose.yml` remains available for local container verification.)*

---

## 2. Prerequisites

- **Northflank Account** with GitHub integration connected to `https://github.com/saran318/NalamAI`.
- **Firebase CLI** (`npm install -g firebase-tools`) and Node.js `>= 20`.
- **API Credentials:** Gemini API keys, Groq API key, and Telegram Bot token.
- **Pre-Built Knowledge Base:** `data_pipeline/data/knowledge_base.json` and `data_pipeline/data/chunks.json` (`186` chunks across `31` diseases for `health_knowledge`).

---

## 3. Northflank Service & GitHub Integration Setup

1. In Northflank, create a **Combined Service** (Build + Deploy) connected via **GitHub Integration**:
   - **Repository:** `https://github.com/saran318/NalamAI`
   - **Branch:** `main`
2. **Build Configuration (Dockerfile):**
   - **Build Type:** `Dockerfile`
   - **Dockerfile Path:** `backend/Dockerfile`
   - **Docker Build Context:** `.` (repository root — required so `backend/Dockerfile` can copy both `backend/` and `data_pipeline/`)
3. **Port & Networking:**
   - Northflank dynamically injects `PORT` at runtime.
   - `backend/Dockerfile` binds Gunicorn to `0.0.0.0:${PORT:-5000}` and exposes container port `5000` (configure Northflank's HTTP port to match or use Northflank's `PORT` env injection with public HTTPS enabled).
4. **Health Check:**
   - **Path:** `/health`
   - **Protocol:** HTTP
   - **Initial Delay / Timeout:** Allow up to `90s–180s` on cold start for `paraphrase-multilingual-MiniLM-L12-v2` model preload.
   - `GET /health` returns HTTP `200` JSON `{"status": "healthy", "service": "nalamai-backend"}`.

---

## 4. Northflank Persistent Volume Configuration (ChromaDB)

ChromaDB runs embedded inside the backend container (never exposed as a public database port). Do **not** rely on ephemeral container storage for ChromaDB.

1. In your Northflank service, create and attach a **Persistent Volume**:
   - **Container Mount Path:** `/app/data_pipeline/data/chroma_store`
   - **Permissions:** Container runs as non-root user `nalamai` (created via `useradd -m nalamai`, UID `1000` in `python:3.11-slim`). Ensure the volume mount is writable by `nalamai` (UID `1000`).
2. **Seeding Initial ChromaDB Data into the Volume:**
   - Mounting an empty Northflank Persistent Volume at `/app/data_pipeline/data/chroma_store` overlays the directory in the container image.
   - On first deploy, open a shell in the running Northflank container (Northflank **Exec / Shell** tab) and build the `health_knowledge` collection once from the tracked `chunks.json`:
     ```bash
     cd /app
     python -m data_pipeline.pipeline.build_index
     ```
   - Verify `186` records exist in `health_knowledge`:
     ```bash
     python -c "import chromadb; c=chromadb.PersistentClient(path='/app/data_pipeline/data/chroma_store'); col=c.get_collection('health_knowledge'); print(col.name, col.count())"
     ```
   - Subsequent deployments preserve the data on the persistent volume without recreating or deleting existing records.
3. **Optional HuggingFace Cache Volume:**
   - `backend/Dockerfile` sets `ENV HF_HOME=/home/nalamai/.cache/huggingface`. You may optionally mount a second cache volume there to avoid re-downloading SentenceTransformer weights on container restarts.

---

## 5. Required Northflank Environment Variables & Secrets

Configure these in Northflank's **Environment Variables** (mark API keys/tokens as **Secrets**; never commit `.env` files):

```env
# RAG
RAG_TOP_K=5
MOCK_MODE=false

# CORS: exact Firebase Hosting origin(s), comma-separated, no trailing slash (no wildcard *)
FRONTEND_ORIGINS=https://YOUR_FIREBASE_PROJECT.web.app,https://YOUR_FIREBASE_PROJECT.firebaseapp.com

# Rate limiting & payload size
RATE_LIMIT_ENABLED=true
RATE_LIMIT_CHAT_PER_MINUTE=30
MAX_CONTENT_LENGTH_BYTES=65536

# Trust Northflank's reverse proxy hop for real client IP
TRUST_PROXY_COUNT=1

# AI keys (Northflank Secrets)
GEMINI_API_KEY_1=your_gemini_api_key_1
GEMINI_API_KEY_2=your_gemini_api_key_2
GEMINI_MODEL=gemini-3.6-flash
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=groq/compound

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_WEBHOOK_SECRET_TOKEN=your_webhook_secret_token
```

Note: Northflank injects `PORT` dynamically; do not hardcode `PORT` in production unless required by your Northflank port mapping.

---

## 6. Firebase Hosting Frontend Configuration

Firebase Hosting configuration (`Nalam_Frontend/firebase.json`), `.firebaserc.example`, SPA rewrites (`** -> /index.html`), and build scripts remain unchanged.

1. Copy `Nalam_Frontend/.firebaserc.example` to `Nalam_Frontend/.firebaserc` with your Firebase project ID.
2. Copy `Nalam_Frontend/.env.production.example` to `Nalam_Frontend/.env.production` and set `VITE_API_BASE_URL` to your Northflank service's public HTTPS URL:
   ```env
   VITE_API_BASE_URL=https://YOUR_NORTHFLANK_SERVICE_URL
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

---

## 7. Telegram Bot Integration

- `GET /telegram/info` returns `{ configured, username, url }` for the frontend floating Telegram button and `/contact` page.
- `POST /telegram/webhook` receives Telegram Bot updates; register the Northflank HTTPS webhook URL:
  ```bash
  curl -X POST "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook" \
    -d "url=https://YOUR_NORTHFLANK_SERVICE_URL/telegram/webhook" \
    -d "secret_token=<TELEGRAM_WEBHOOK_SECRET_TOKEN>"
  ```

---

## 8. Security Controls Summary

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

## 9. Local Docker Verification

```bash
docker compose config
docker compose build
docker compose up -d
```

`docker-compose.yml` sets `PORT=5000` and `HF_HOME=/home/nalamai/.cache/huggingface`, mounts `./data_pipeline/data/chroma_store`, and routes local traffic through `deploy/nginx/nginx.conf`.

---

## 10. Post-Deploy Verification Checklist

```bash
# 1. Health check
curl -i https://YOUR_NORTHFLANK_SERVICE_URL/health

# 2. CORS preflight from Firebase Hosting origin
curl -i -X OPTIONS https://YOUR_NORTHFLANK_SERVICE_URL/api/chat \
  -H "Origin: https://YOUR_FIREBASE_PROJECT.web.app" \
  -H "Access-Control-Request-Method: POST"

# 3. Non-streaming chat
curl -i -X POST https://YOUR_NORTHFLANK_SERVICE_URL/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What are symptoms of dengue?","lang":"en"}'

# 4. Streaming chat (SSE)
curl -N -X POST https://YOUR_NORTHFLANK_SERVICE_URL/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message":"What are symptoms of dengue?","lang":"en"}'
```

---

## 11. Troubleshooting & Rollback

- **Cold-start healthcheck timeout:** Downloading `paraphrase-multilingual-MiniLM-L12-v2` can take up to ~90s; configure Northflank healthcheck initial delay accordingly.
- **CORS blocked:** Verify `FRONTEND_ORIGINS` in Northflank matches the exact Firebase Hosting URL (no trailing slash).
- **HTTP `429` for all users:** Ensure `TRUST_PROXY_COUNT=1` is set in Northflank so `ProxyFix` reads the client's `X-Forwarded-For` IP.
- **Rollback:** Roll back the service revision in the Northflank dashboard for the backend and run `firebase hosting:rollback` for the frontend.
