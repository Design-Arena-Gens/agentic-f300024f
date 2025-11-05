# PerplexiPlay – Agent Playground & Testing Environment

PerplexiPlay is an open-source platform for building, testing, and benchmarking agentic AI workflows powered by CrewAI, LangChain, and OpenAI. It provides a FastAPI backend with JWT authentication, a Streamlit dashboard for experimentation, and PostgreSQL persistence (with SQLite for local development).

## Features

- 🔐 **JWT Authentication** with refresh tokens, secure hashing (bcrypt/argon2), token revocation
- 👥 **User Management** with preferences storage
- 🤖 **Agent Registry** supporting CrewAI, LangChain, and OpenAI configurations
- 🧪 **Experiment Runner** to execute and record agent experiments
- 📊 **Streamlit Dashboard** for managing agents and experiments visually
- 🐳 **Docker Compose** environment with FastAPI, Streamlit, and PostgreSQL
- ✅ **Automated Tests** (pytest + httpx) and GitHub Actions CI workflow

## Project Structure

```
.
├── backend/                # FastAPI application
│   ├── app/
│   │   ├── api/            # Routers (auth, agents, experiments)
│   │   ├── core/           # Settings & security helpers
│   │   ├── db/             # Database session/base
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Agent engine + experiment orchestration
│   ├── tests/              # Pytest suite
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/               # Streamlit application
│   ├── app.py
│   ├── .streamlit/
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml      # Multi-service environment
├── .env.example            # Environment template
├── .github/workflows/ci.yml# Continuous integration
├── Makefile                # Helper commands
└── README.md
```

## Getting Started

### 1. Clone & Configure

```bash
git clone <repo-url>
cd <repo>
cp .env.example .env
```

Update `.env` with secure values and API keys as needed.

### 2. Local Development (SQLite)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
pip install -r frontend/requirements.txt

# Run backend
uvicorn app.main:app --app-dir backend/app --reload

# In a new terminal, run frontend
streamlit run frontend/app.py
```

### 3. Docker Compose (PostgreSQL)

```bash
docker-compose up --build
```

Services:
- Backend: http://localhost:8000 (API docs at `/docs`)
- Frontend: http://localhost:8501
- PostgreSQL: localhost:5432 (`perplexi` / `perplexi`)

### 4. Testing

```bash
source .venv/bin/activate
pytest backend/tests
```

### 5. Optional Agent Libraries

Install advanced agent integrations when needed:

```bash
pip install -e backend[agentrunners]
```

## API Overview

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Obtain access & refresh tokens |
| POST | `/api/v1/auth/refresh` | Rotate tokens |
| POST | `/api/v1/auth/logout` | Revoke refresh token |
| GET | `/api/v1/agents/` | List agents |
| POST | `/api/v1/agents/` | Create agent configuration |
| PUT | `/api/v1/agents/{id}` | Update agent |
| DELETE | `/api/v1/agents/{id}` | Remove agent |
| POST | `/api/v1/experiments/` | Launch experiment |
| GET | `/api/v1/experiments/` | List experiments |
| GET | `/api/v1/experiments/{id}` | Fetch experiment detail |

Authentication uses `Authorization: Bearer <access_token>`.

## Continuous Integration

GitHub Actions workflow (`.github/workflows/ci.yml`) installs dependencies, runs the FastAPI test suite, and validates Docker build.

## Deployment

1. Ensure environment variables (`DATABASE_URL`, `SECRET_KEY`, API keys) are configured.
2. Build backend and frontend containers or deploy using Vercel/Render.
3. For Vercel deployment of the Streamlit frontend, adapt using Streamlit sharing or host separately.

## License

MIT License. See `LICENSE` (create if required) before distribution.

---
Happy agent building! 🚀
