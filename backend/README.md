# Life Forge AI Backend

FastAPI backend for the Life Forge AI platform.

## Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## API Documentation

Visit `/docs` for Swagger UI or `/redoc` for ReDoc.

## Environment Variables

Copy `.env.example` to `.env` and configure:

- `DATABASE_URL`: SQLite or PostgreSQL connection string
- `OLLAMA_BASE_URL`: Ollama server URL (default: http://localhost:11434)
- `OLLAMA_MODEL`: Ollama model to use (default: llama3)
- `USE_OLLAMA`: Set to `true` to use Ollama, `false` to use OpenAI
- `OPENAI_API_KEY`: OpenAI API key (optional, if not using Ollama)
