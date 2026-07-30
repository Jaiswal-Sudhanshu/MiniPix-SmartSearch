# Coding Standards

## Python (Backend)

- **PEP-8** formatting; prefer `black`-compatible style (line length ~110 as used throughout this repo).
- **Type hints are mandatory** on all function signatures, including return types.
- **Docstrings** on every module, class, and non-trivial function, explaining *why* not just *what*.
- **No bare `except:`** — catch specific exceptions (see `app/services/cache_service.py` for the pattern of degrading gracefully on `redis.RedisError`).
- **Dependency injection over globals**: FastAPI `Depends()` for DB sessions and current-user resolution; no module-level mutable state except cached singletons (`@lru_cache`) for expensive resources (embedding model, LLM client, vector store).
- **Logging, not print**: always `from app.core.logging_config import logger`.
- **No secrets in code**: everything sensitive comes from `Settings` (env vars); never hard-code API keys, passwords, or JWT secrets.
- **Layering is enforced**: see `docs/developer_guide.md` for which layers may import which.

## React / JavaScript (Frontend)

- Functional components with hooks; no class components.
- One component per file, named exports avoided in favor of default export for page/component files.
- API calls go through `src/api/` — components never call `axios`/`fetch` directly.
- Tailwind utility classes for styling; avoid inline `style={{}}` except for truly dynamic values.
- Keep components presentational where possible; side effects and data fetching live in the page component, not deep in shared UI components.

## Commit / PR Standards

See `docs/contribution_guide.md` for commit message format and PR checklist.

## Testing Standards

- Unit tests must not require external services (no live Postgres/Redis/Chroma) — mock or use pure functions.
- Integration tests may assume `docker compose up postgres redis` is running.
- New endpoints require at least one integration test covering the happy path and one covering an auth/validation failure.
