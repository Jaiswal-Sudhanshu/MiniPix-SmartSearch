# Sequence Diagrams

## 1. Chat / RAG Query

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant F as React Frontend
    participant A as FastAPI /chat
    participant CS as ChatService
    participant RS as RagService
    participant Cache as Redis
    participant RT as Retriever
    participant VDB as ChromaDB
    participant LLM as LLM (OpenAI/Llama)
    participant DB as PostgreSQL

    U->>F: Types a question
    F->>A: POST /api/v1/chat (JWT, message)
    A->>A: Validate JWT, rate limit
    A->>CS: handle_message(user_id, message, chat_id)
    CS->>DB: get_or_create chat, load recent messages
    CS->>DB: persist user message
    CS->>RS: answer_question(question, history)
    RS->>Cache: GET cached answer (first-turn only)
    alt cache hit
        Cache-->>RS: cached answer
    else cache miss
        RS->>RT: retrieve(question, top_k, filters)
        RT->>VDB: similarity_search_with_relevance_scores
        VDB-->>RT: ranked chunks
        RT-->>RS: chunks above score threshold
        RS->>LLM: invoke(grounded prompt)
        LLM-->>RS: generated answer
        RS->>Cache: SET cached answer
    end
    RS-->>CS: RagAnswer(answer, sources, grounded)
    CS->>DB: persist assistant message + citations
    CS-->>A: ChatResponse
    A-->>F: 200 OK (answer, sources, grounded)
    F-->>U: Renders answer bubble + citations
```

## 2. Ingestion Pipeline

```mermaid
sequenceDiagram
    participant Admin
    participant A as FastAPI /ingest
    participant Loader as Document Loaders
    participant Clean as Text Cleaning
    participant Chunk as Chunker
    participant Emb as Embedding Model
    participant VDB as ChromaDB
    participant DB as PostgreSQL (documents table)

    Admin->>A: POST /api/v1/ingest (admin JWT)
    A->>A: Verify is_admin
    loop for each registered source
        A->>Loader: load_<source>()
        Loader-->>A: raw Documents
        A->>Clean: clean_text() (inside loader)
        A->>DB: compute checksum, compare to last ingest
        alt unchanged
            A->>A: skip source
        else changed or new
            A->>Chunk: chunk_documents()
            Chunk-->>A: chunks
            A->>Emb: embed chunks (via Chroma add_documents)
            Emb->>VDB: upsert vectors + metadata
            A->>DB: record Document(source, chunk_count, checksum)
        end
    end
    A-->>Admin: IngestResponse (documents_processed, chunks_created)
```
