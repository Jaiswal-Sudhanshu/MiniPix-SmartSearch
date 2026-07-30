# Architecture

MiniPIX SmartSearch follows **Clean Architecture**: each layer only knows about the layer directly beneath it, dependencies point inward, and the RAG/LLM machinery is fully swappable without touching business logic or the API surface.

## Layered Flow

```mermaid
flowchart TD
    A[Presentation Layer - React/Vite/Tailwind] --> B[API Layer - FastAPI Routers]
    B --> C[Business Logic - Services]
    C --> D[RAG Service]
    D --> E[Retriever]
    E --> F[Vector Database - ChromaDB]
    F --> G[Embedding Model - BGE-base-en-v1.5]
    D --> H[LLM - OpenAI GPT-5 / Llama-compatible]
    C --> I[(PostgreSQL)]
    C --> J[(Redis Cache)]
```

## Layer Responsibilities

| Layer | Location | Responsibility |
|---|---|---|
| Presentation | `frontend/` | React SPA: chat UI, movie browsing, auth |
| API | `backend/app/api/v1/endpoints/` | Request/response schemas, HTTP concerns, auth guards, rate limiting |
| Business Logic | `backend/app/services/` | Orchestrates repositories + RAG service, no HTTP or SQL details |
| RAG Service | `backend/app/services/rag_service.py` | Adds caching around the RAG pipeline |
| Retriever | `backend/app/rag/retriever/` | Similarity search + metadata filtering + relevance threshold |
| Vector DB | ChromaDB (`backend/app/rag/retriever/vector_store.py`) | Persisted embeddings store |
| Embedding Model | `backend/app/rag/embeddings/` | BAAI/bge-base-en-v1.5 via HuggingFaceEmbeddings |
| LLM | `backend/app/rag/llm/llm_client.py` | Pluggable: OpenAI GPT-5 today, any OpenAI-compatible Llama server tomorrow |
| Persistence | `backend/app/repositories/`, `backend/app/models/` | PostgreSQL via SQLAlchemy |
| Cache | `backend/app/services/cache_service.py` | Redis, degrades gracefully on outage |

## Why This Split?

- **Repositories** isolate SQL from business rules, so services are unit-testable against fakes and the ORM can change without touching services.
- **RAG is layered internally** (loader → cleaner → chunker → embedder → vector store → retriever → prompt → LLM) so any single stage can be swapped (e.g. a different chunking strategy, or a different vector DB) without a cascading rewrite.
- **The LLM is abstracted behind `get_llm()`**, returning a LangChain `BaseChatModel`. Both OpenAI and self-hosted Llama use `ChatOpenAI` under the hood — Llama inference servers (vLLM, Ollama, TGI) all expose an OpenAI-compatible `/v1/chat/completions` endpoint, so switching `LLM_PROVIDER=llama` + `LLAMA_BASE_URL` is the entire migration.
- **Grounding lives in two places on purpose**: a similarity-score threshold in the retriever (so weak matches never reach the LLM), and an explicit no-hallucination system prompt (so the LLM defers to "I don't have that information" when context is thin).

## Request Path for a Chat Query

1. React sends `POST /api/v1/chat` with a JWT.
2. FastAPI validates the JWT (`middleware/auth_dependency.py`) and applies rate limiting.
3. `ChatService` loads/creates a `Chat`, fetches recent `Message` history for short-term memory.
4. `RagService` checks Redis for a cached answer (first-turn, stateless queries only).
5. On a cache miss, `run_rag_pipeline()`:
   - Embeds the query (BGE) and retrieves top-K chunks from ChromaDB above the relevance threshold.
   - Builds a grounded prompt with numbered context + short chat history.
   - Calls the LLM (OpenAI GPT-5 by default).
6. The assistant message (with source citations) is persisted to PostgreSQL and returned to the client.

See `docs/sequence_diagram.md` for the full call sequence.
