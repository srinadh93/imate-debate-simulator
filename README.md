# AI-Powered Climate Policy Debate Simulator

A local-first, multi-agent debate simulator using FastAPI + Ollama. Three agents represent USA, EU, and China debating climate policy with a basic RAG approach.

## Project Structure
- `.env.example` - environment templates
- `docker-compose.yml` - starts ollama and API
- `Dockerfile` - containerized API service
- `requirements.txt` - Python dependencies
- `main.py` - FastAPI app with health/policy/debate endpoints
- `agents/debater.py` - per-agent prompt building + Ollama call
- `core/rag_service.py` - policy load and simple context retrieval
- `data/policies` - policy JSON files
- `static` - simple web interface
- `tests` - pytest integration tests

## Setup
1. Copy `.env.example` to `.env` and adjust if needed.
2. Build and run:
   ```bash
   docker compose up --build
   ```
3. Access:
   - API: http://localhost:8000
   - Swagger: http://localhost:8000/docs
   - UI: http://localhost:8000/static/index.html

## Endpoints
- `GET /health` - health check
- `GET /policies/{country}` - get country policy JSON
- `POST /debate/start` - body: `{ "topic": "...", "rounds": 1 }`

## Notes
- Ollama model: default `1lama3:8b` (configurable via `.env`).
- No external cloud required; all the logic is local.

## Testing
```bash
pip install -r requirements.txt
pytest -q
```

## Extra Configuration
`docker-compose.yml` includes:
- ollama service with persistent volume
- health checks
- API depends on ollama ready state

## Implementation details
- RAG: simple keyword scoring on policy points, returns top 4 relevant points
- Agent: constructs structured prompt, requests Ollama completion, fallback static response on failure
- Debate flow: sequential agent turns by round in `POST /debate/start`
