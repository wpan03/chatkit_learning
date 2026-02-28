# Minimal Self-Hosted ChatKit Data Query Agent

This project is a local learning MVP for ChatKit:
- `backend/`: FastAPI + self-hosted ChatKit endpoint + one query tool over JSON data.
- `frontend/`: React + `@openai/chatkit-react` UI.
- `backend/app/data/customers.json`: first queryable dataset.

## Prerequisites

- Python 3.11+
- Node.js 18+
- `uv` ([install guide](https://docs.astral.sh/uv/getting-started/installation/))
- `OPENAI_API_KEY` set in your shell

## Setup

```bash
uv sync --dev
npm install
npm --prefix frontend install
```

## Run (single command)

```bash
npm run dev
```

This starts:
- Backend: `http://127.0.0.1:8000`
- Frontend: `http://127.0.0.1:3000`

## Endpoints

- `GET /health` -> `{ "ok": true }`
- `POST /chat` -> compatibility endpoint for simple message payloads.
- `POST /chatkit` -> self-hosted ChatKit transport endpoint used by the UI.

Example `POST /chat` payload:

```json
{
  "messages": [
    { "role": "user", "content": "Show enterprise healthcare customers active this month" }
  ],
  "max_results": 5
}
```

## Tests

```bash
uv run pytest backend/tests
```

## Sample prompts

- `show enterprise customers active this month`
- `find healthcare customers with high ARR`
- `which retail accounts were recently active`

## Notes

- Querying is deterministic token-overlap ranking for learning clarity (no embeddings).
- Agent tool: `query_customers(query, max_results=5)`.
- Responses are dataset-grounded and return a no-results message when nothing matches.
