# Developer Guide

## Codebase Orientation

```
backend/app/
  core/          # config, security, logging - no business logic
  api/v1/        # HTTP layer only: routers + endpoint handlers
  schemas/       # Pydantic request/response contracts
  models/        # SQLAlchemy ORM tables
  repositories/  # SQL queries, isolated from business rules
  services/      # business logic, orchestrates repositories + rag
  rag/           # the RAG pipeline: loaders, chunking, embeddings, retriever, prompts, llm
  middleware/    # auth dependency, rate limiter, error handlers
  utils/         # small stateless helpers (text cleaning)
  db/            # SQLAlchemy engine/session
```

**Rule of thumb**: dependencies point downward only. `api/` may import `services/`; `services/` may import `repositories/` and `rag/`; nothing in `rag/`, `repositories/`, or `models/` should ever import from `api/` or `services/`.

## Adding a New Data Source to the RAG Pipeline

1. Add the raw file to `backend/data/`.
2. Write a loader function in `app/rag/loaders/document_loader.py` returning `list[Document]` with `metadata={"source", "doc_type", "external_id", ...}`.
3. Register it in `SOURCE_LOADERS`.
4. Run `python -m scripts.ingest_data` (or `POST /ingest`) — no other code changes needed; chunking, embedding, and storage are generic.

## Adding a New API Endpoint

1. Define request/response schemas in `app/schemas/`.
2. Add business logic in `app/services/` (or extend an existing service).
3. Add the route in `app/api/v1/endpoints/<domain>.py`.
4. Register the router in `app/api/v1/router.py` if it's a new file.
5. Add an integration test in `tests/integration/`.

## Swapping the LLM

Everything routes through `app/rag/llm/llm_client.py::get_llm()`. To add a third provider (e.g. Anthropic), add a branch there returning any LangChain `BaseChatModel` — nothing else in the codebase needs to change, since `rag/pipeline.py` only calls `llm.invoke(messages)`.

## Coding Standards

See `docs/coding_standards.md`.

## Running Tests Locally

```bash
cd backend
pytest -v                     # all tests
pytest tests/unit -v          # unit tests only, no external services needed
pytest tests/integration -v   # requires Postgres/Redis running (docker compose up postgres redis)
```

## Useful Commands

| Command | Purpose |
|---|---|
| `python -m scripts.ingest_data` | Create tables, seed movies, ingest RAG sources |
| `uvicorn app.main:app --reload` | Run the API with hot reload |
| `docker compose up --build` | Full stack locally |
| `docker compose exec backend python -m scripts.ingest_data` | Ingest inside a running container |
