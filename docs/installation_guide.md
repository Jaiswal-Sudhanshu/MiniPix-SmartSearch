# Installation Guide (Local Development, No Docker)

## Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL 16 running locally (or via a container)
- Redis 7 running locally

## 1. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env: set JWT_SECRET_KEY, OPENAI_API_KEY, and point
# POSTGRES_HOST / REDIS_HOST at localhost if not using Docker.
```

Create the database:
```bash
createdb minipix
```

Run migrations / seed data:
```bash
python -m scripts.ingest_data
```
This creates all tables, seeds the `movie_metadata` table from `/data/movies.json`, and ingests every data source into ChromaDB.

Start the API:
```bash
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for Swagger UI.

## 2. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Visit `http://localhost:5173`.

## 3. Run Tests

```bash
cd backend
pytest
```

## 4. Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| `psycopg2.OperationalError` | Postgres not running or wrong host/port | Check `.env` `POSTGRES_HOST`/`POSTGRES_PORT` |
| `redis.exceptions.ConnectionError` | Redis not running | App still works (cache disabled); start Redis to enable caching |
| Embedding model download is slow on first run | BGE model (~440MB) downloads from HuggingFace on first use | Wait once; it's cached under `~/.cache/huggingface` afterwards |
| `401 Unauthorized` on `/chat` | Missing/expired JWT | Log in via `/auth/login`, pass `Authorization: Bearer <token>` |
