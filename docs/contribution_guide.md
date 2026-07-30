# Contribution Guide

Thank you for contributing to MiniPIX SmartSearch.

## Workflow

1. Fork the repository and create a feature branch: `git checkout -b feat/short-description`
2. Make your changes, following `docs/coding_standards.md`.
3. Add or update tests for any behavior change — PRs without tests for new logic will be asked to add them.
4. Run the full test suite: `pytest` (backend), `npm run lint` (frontend).
5. Commit using [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
6. Open a PR against `main` with a clear description of *what* changed and *why*.

## PR Checklist

- [ ] Tests added/updated and passing
- [ ] No secrets or API keys committed
- [ ] New environment variables documented in `.env.example`
- [ ] Public API changes reflected in `docs/api_documentation.md`
- [ ] Type hints and docstrings on new functions/classes
- [ ] No direct SQL in `api/` or `services/` (use `repositories/`)

## Reporting Bugs

Open an issue with: steps to reproduce, expected vs. actual behavior, and relevant logs (redact secrets). For RAG quality issues (bad answers, hallucinations), include the exact query and, if possible, the `sources`/`grounded` fields from the `/chat` response.

## Code Review Expectations

- Small, focused PRs review faster than large ones.
- Architecture-layer boundaries (see `docs/developer_guide.md`) are enforced in review — business logic belongs in `services/`, not in route handlers or repositories.
