# Database Design

PostgreSQL is the system of record for users, conversations, movie metadata, and an ingestion registry. ChromaDB (separate, not shown here) stores vector embeddings and is kept in sync via the `documents` table's checksum tracking.

## Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ CHATS : owns
    CHATS ||--o{ MESSAGES : contains

    USERS {
        uuid id PK
        string email UK
        string full_name
        string hashed_password
        bool is_active
        bool is_admin
        datetime created_at
        datetime updated_at
    }

    CHATS {
        uuid id PK
        uuid user_id FK
        string title
        datetime created_at
    }

    MESSAGES {
        uuid id PK
        uuid chat_id FK
        string role
        text content
        jsonb sources
        datetime created_at
    }

    DOCUMENTS {
        uuid id PK
        string source_name
        string doc_type
        int chunk_count
        string checksum
        datetime ingested_at
    }

    MOVIE_METADATA {
        uuid id PK
        string external_id UK
        string title
        string language
        string_array genres
        int release_year
        float rating
        text description
        string_array cast
        string director
        string poster_url
        datetime created_at
    }
```

## Notes

- `DOCUMENTS` has no foreign key relationship to the other tables by design — it's a lightweight registry tracking what's been pushed into ChromaDB (source name, chunk count, content checksum), used purely to make `/ingest` idempotent.
- `MOVIE_METADATA` is intentionally denormalized (genres/cast as arrays) since it only serves fast, structured browsing (`GET /movies`) — semantic recommendation queries go through ChromaDB instead, not this table.
- `MESSAGES.sources` is a JSONB column holding the list of source citations returned alongside an assistant reply, so full conversation history (including citations) can be replayed via `GET /chat/{id}/history` without re-querying the vector store.
