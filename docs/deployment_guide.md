# Deployment Guide (Docker Compose)

## 1. Clone and Configure

```bash
git clone <repo-url> minipix-smartsearch
cd minipix-smartsearch
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Edit `backend/.env` and set, at minimum:
- `JWT_SECRET_KEY` — generate with `python -c "import secrets; print(secrets.token_urlsafe(64))"`
- `POSTGRES_PASSWORD`
- `OPENAI_API_KEY` (or set `LLM_PROVIDER=llama` and `LLAMA_BASE_URL` for a self-hosted model)
- `CORS_ORIGINS` — set to your actual frontend origin in production

## 2. Build and Start

```bash
docker compose up --build -d
```

This starts: `postgres`, `redis`, `backend` (FastAPI on :8000), `frontend` (nginx on :5173).

## 3. Seed the Knowledge Base

Run the ingestion script once, inside the backend container:
```bash
docker compose exec backend python -m scripts.ingest_data
```

Or trigger it via the API as an admin user:
```bash
curl -X POST http://localhost:8000/api/v1/ingest -H "Authorization: Bearer <admin_token>"
```

## 4. Verify

```bash
curl http://localhost:8000/api/v1/health
```
Expect `"status": "ok"` with `database`, `redis`, and `vector_store` all `"ok"`.

Open the app at `http://localhost:5173`.

## 5. Switching the LLM Provider

To move from OpenAI GPT-5 to a self-hosted Llama model (e.g. served via vLLM or Ollama at an OpenAI-compatible endpoint):

```env
LLM_PROVIDER=llama
LLAMA_BASE_URL=http://your-llama-server:8080/v1
LLAMA_MODEL_NAME=llama-3.1-8b-instruct
```

Restart the backend container. No code changes are required — see `app/rag/llm/llm_client.py`.

## 6. Production Hardening Checklist

- [ ] Put the backend behind a reverse proxy (nginx/Traefik) with TLS termination
- [ ] Use a managed PostgreSQL instance with automated backups, not the compose volume
- [ ] Use a managed Redis instance (or enable AOF persistence) for cache durability
- [ ] Set `DEBUG=false` and `APP_ENV=production` in `backend/.env`
- [ ] Restrict `CORS_ORIGINS` to your real frontend domain(s)
- [ ] Rotate `JWT_SECRET_KEY` via a secrets manager (Vault, AWS Secrets Manager, etc.), not a plain `.env` file, in production
- [ ] Mount `storage/chroma` on persistent, backed-up volume/disk
- [ ] Put horizontal replicas of `backend` behind a load balancer; Redis-backed rate limiting (already configured) keeps limits consistent across replicas
- [ ] Ship container logs (`storage/logs`, stdout) to a centralized log aggregator

## 7. Scaling Notes

- **Backend**: stateless, horizontally scalable behind a load balancer (session state lives in Postgres/Redis, not in-process).
- **ChromaDB**: for high query volume, migrate from local persistent Chroma to a dedicated Chroma server or a managed vector DB (Pinecone/Weaviate/pgvector) — the `Retriever` interface (`retrieve()`) does not need to change, only `vector_store.py`.
- **Embedding model**: currently runs in-process on CPU; for high ingestion throughput, move `embedding_service.py` to a dedicated GPU-backed inference service.
