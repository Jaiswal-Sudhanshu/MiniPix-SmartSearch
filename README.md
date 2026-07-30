# MiniPIX SmartSearch

AI-powered semantic search and knowledge assistant for the MiniPIX OTT platform, built with Retrieval-Augmented Generation (RAG). Answers are grounded strictly in an ingested knowledge base (movie catalog, FAQs, subscription plans, privacy policy, terms & conditions, help center) — **no hallucinated movies, prices, or policies.**

```
"Recommend Bhojpuri comedy movies"
"Show thriller movies released after 2024"
"What subscription plans are available?"
"How can I cancel my subscription?"
```

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Axios |
| Backend | Python, FastAPI |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Embedding Model | BAAI/bge-base-en-v1.5 |
| LLM | OpenAI GPT-5 (pluggable to self-hosted Llama, zero code changes) |
| Database | PostgreSQL |
| Cache | Redis |
| Auth | JWT |
| Deployment | Docker, Docker Compose |

## Quickstart (Docker Compose)

```bash
git clone <repo-url> minipix-smartsearch
cd minipix-smartsearch
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# edit backend/.env: set JWT_SECRET_KEY, POSTGRES_PASSWORD, OPENAI_API_KEY

docker compose up --build -d
docker compose exec backend python -m scripts.ingest_data
```

- App: http://localhost:5173
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

See `docs/deployment_guide.md` for production hardening and `docs/installation_guide.md` for running without Docker.

## Project Structure

```
minipix-smartsearch/
├── backend/
│   ├── app/
│   │   ├── core/            # config, security, logging
│   │   ├── api/v1/           # FastAPI routers & endpoints
│   │   ├── schemas/          # Pydantic contracts
│   │   ├── models/           # SQLAlchemy ORM
│   │   ├── repositories/     # data access layer
│   │   ├── services/         # business logic
│   │   ├── rag/               # RAG pipeline (loaders, chunking, embeddings, retriever, prompts, llm)
│   │   ├── middleware/        # auth, rate limiting, error handling
│   │   ├── db/                 # engine/session
│   │   └── utils/              # helpers
│   ├── data/                    # sample OTT knowledge base (JSON/Markdown)
│   ├── scripts/ingest_data.py   # CLI: seed Postgres + ingest into Chroma
│   ├── tests/{unit,integration}
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                    # React + Vite + Tailwind SPA
├── docs/                        # architecture, API, deployment, dev docs
├── docker-compose.yml
└── README.md
```

## Architecture

Clean Architecture, strictly layered:

```
Presentation → API → Business Logic → RAG Service → Retriever → Vector DB → Embedding Model → LLM
```

Full diagrams: `docs/architecture.md`, `docs/sequence_diagram.md`, `docs/database_diagram.md`.

## Key Design Decisions

- **No hallucinations by construction**: retrieval applies a relevance-score threshold before anything reaches the LLM, and the system prompt explicitly instructs the model to say "I don't know" rather than invent facts when context is insufficient (`grounded: false` in the API response signals this to clients).
- **LLM is pluggable**: `app/rag/llm/llm_client.py` is the only file that knows about OpenAI vs. Llama. Set `LLM_PROVIDER=llama` + `LLAMA_BASE_URL` to point at any OpenAI-compatible self-hosted inference server — no other code changes.
- **Idempotent ingestion**: source documents are checksummed; re-running ingestion skips unchanged sources, making it safe to run on every deploy.
- **Graceful degradation**: Redis outages disable caching/rate-limit precision but never take the API down (see `cache_service.py`).

## Documentation Index

| Doc | Contents |
|---|---|
| `docs/architecture.md` | Layered architecture, component responsibilities |
| `docs/sequence_diagram.md` | Chat & ingestion request flows |
| `docs/database_diagram.md` | PostgreSQL ER diagram |
| `docs/api_documentation.md` | Every endpoint with examples |
| `docs/installation_guide.md` | Local dev setup without Docker |
| `docs/deployment_guide.md` | Docker Compose production deployment |
| `docs/developer_guide.md` | Codebase orientation, how to extend the pipeline |
| `docs/contribution_guide.md` | PR workflow, checklist |
| `docs/coding_standards.md` | Python/React style rules |

## Testing

```bash
cd backend
pytest -v
```

Unit tests cover text cleaning, chunking, document loaders, and JWT/password security. Integration tests cover health, FAQ, auth flow, and auth-guarded chat access.

## License

Proprietary sample project for demonstration purposes.
