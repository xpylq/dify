# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Dify is an open-source LLM application development platform with an intuitive interface combining AI workflows, RAG pipelines, agent capabilities, model management, and observability features.

**Architecture**: Full-stack application with Python backend (Flask) and Next.js frontend
- **Backend (api/)**: Flask-based API service with Celery workers for async tasks
- **Frontend (web/)**: Next.js 15 application with React 19
- **Deployment**: Docker Compose with multiple middleware services (PostgreSQL, Redis, Weaviate/other vector DBs)

## Development Setup

### Backend (Python)

**Package Manager**: UV (replaced Poetry in v1.3.0)
- Python version: >=3.11, <3.13
- Location: `api/`

**Start middleware services first**:
```bash
cd docker
cp middleware.env.example middleware.env
docker compose -f docker-compose.middleware.yaml --profile weaviate -p dify up -d
cd ../api
```

**Backend setup**:
```bash
# Install UV
pip install uv
# or: brew install uv

# Copy environment
cp .env.example .env

# Generate SECRET_KEY (Mac)
secret_key=$(openssl rand -base64 42)
sed -i '' "/^SECRET_KEY=/c\\
SECRET_KEY=${secret_key}" .env

# Install dependencies
uv sync --dev

# Run migrations
uv run flask db upgrade

# Start backend
uv run flask run --host 0.0.0.0 --port=5001 --debug
```

**Start Celery workers** (for async tasks like dataset importing, document indexing):
```bash
uv run celery -A app.celery worker -P gevent -c 1 --loglevel INFO -Q dataset,generation,mail,ops_trace,app_deletion,plugin

# Celery beat (scheduled tasks) - separate terminal
uv run celery -A app.celery beat
```

**Run tests**:
```bash
uv sync --dev
uv run -P api bash dev/pytest/pytest_all_tests.sh
```

### Frontend (Next.js)

**Package Manager**: pnpm v10.x
- Node.js: >= v22.11.x
- Location: `web/`

**Frontend setup**:
```bash
cd web

# Install dependencies
pnpm install

# Configure environment
cp .env.example .env.local
# Edit .env.local to point to backend:
# NEXT_PUBLIC_API_PREFIX=http://localhost:5001/console/api
# NEXT_PUBLIC_PUBLIC_API_PREFIX=http://localhost:5001/api

# Start dev server
pnpm run dev  # Opens at http://localhost:3000
```

**Build for production**:
```bash
pnpm run build
pnpm run start  # or: pnpm run start --port=3001 --host=0.0.0.0
```

**Run tests**:
```bash
pnpm run test
pnpm run test:watch
```

**Linting**:
```bash
pnpm run lint
pnpm run eslint-fix
```

**Storybook** (UI component development):
```bash
pnpm storybook  # Opens at http://localhost:6006
```

### Docker Development

**Start full stack with Docker Compose**:
```bash
cd docker
cp .env.example .env
docker compose up -d
# Access at http://localhost/install
```

**Build Docker images**:
```bash
# From root directory
make build-web
make build-api
make build-all
```

## Code Architecture

### Backend Structure (`api/`)

**Core modules** (`api/core/`):
- `agent/` - LLM agent implementations (Function Calling, ReAct)
- `app/` - Application-level orchestration
- `callback_handler/` - Event callbacks for workflows
- `entities/` - Core domain entities
- `file/` - File processing and storage
- `helper/` - Utility helpers
- `indexing_runner.py` - Document indexing pipeline
- `llm_generator/` - LLM response generation
- `mcp/` - Model Context Protocol integration
- `memory/` - Conversation memory management
- `model_runtime/` - Model provider integrations
- `ops/` - Operations and observability
- `plugin/` - Plugin system
- `prompt/` - Prompt engineering and management
- `rag/` - RAG (Retrieval-Augmented Generation) pipeline
- `tools/` - 50+ built-in tools for agents
- `workflow/` - Visual workflow engine

**Other key directories**:
- `controllers/` - API route controllers
- `extensions/` - Flask extensions (auth, storage, etc.)
- `models/` - SQLAlchemy database models
- `services/` - Business logic layer
- `tasks/` - Celery async tasks
- `repositories/` - Data access layer
- `migrations/` - Database migrations (Flask-Migrate)

**Configuration**:
- `configs/` - Application configuration
- `.env.example` - Environment variables template
- `pyproject.toml` - UV dependency management

**Dependency groups** (see `api/pyproject.toml`):
- `dev` - Development and testing dependencies
- `storage` - Cloud storage clients (S3, Azure, GCS, etc.)
- `tools` - Additional tool dependencies
- `vdb` - Vector database clients (Weaviate, Qdrant, Milvus, etc.)

### Frontend Structure (`web/`)

**Next.js App Router** (`web/app/`):
- Uses Next.js 15 App Router structure
- Route groups: `(commonLayout)/`, `(shareLayout)/`
- Main sections: `account/`, `components/`, `signin/`, `install/`, etc.

**Key directories**:
- `app/components/` - React components organized by feature
- `context/` - React contexts for state management
- `hooks/` - Custom React hooks
- `i18n/` - Internationalization (multiple languages)
- `models/` - TypeScript type definitions
- `service/` - API client services
- `utils/` - Utility functions

**State Management**:
- Zustand for global state
- React Context for scoped state
- SWR and TanStack Query for data fetching

**Styling**:
- Tailwind CSS with custom configuration
- Component variance authority (CVA) for variant styles

**Component Development**:
- Storybook for isolated component development
- Jest + React Testing Library for unit tests
- Test files: `*.spec.ts` or `*.spec.tsx` beside source files

## Key Features Implementation

### 1. Workflow Engine
Visual canvas-based AI workflows with node-based orchestration located in `api/core/workflow/`

### 2. Model Support
Integration with 100+ LLM providers in `api/core/model_runtime/` - supports GPT, Claude, Llama, Mistral, and OpenAI-compatible models

### 3. RAG Pipeline
Document processing and retrieval system in `api/core/rag/`:
- Document ingestion and parsing (PDF, PPT, DOCX, etc.)
- Text chunking and embedding
- Vector storage and retrieval

### 4. Agent System
Agent implementations in `api/core/agent/`:
- Function calling based agents
- ReAct pattern agents
- 50+ built-in tools in `api/core/tools/`

### 5. Plugin System
Located in `api/core/plugin/` - supports custom model runtimes and tools
- Plugin repository: https://github.com/langgenius/dify-plugins
- Official plugins: https://github.com/langgenius/dify-official-plugins

## Testing Strategy

### Backend Tests
- Location: `api/tests/`
- Framework: pytest with testcontainers
- Configuration: `api/pytest.ini` and `api/pyproject.toml` ([tool.pytest_env])
- Run: `uv run -P api bash dev/pytest/pytest_all_tests.sh`

### Frontend Tests
- Location: `web/__tests__/` and `*.spec.tsx` files
- Framework: Jest + React Testing Library
- Configuration: `web/jest.config.ts`
- Run: `pnpm run test`

## Common Development Patterns

### Backend Patterns
- **Services layer**: Business logic in `api/services/`
- **Repository pattern**: Data access in `api/repositories/`
- **Event-driven**: Callbacks in `api/core/callback_handler/`
- **Async tasks**: Celery tasks in `api/tasks/`
- **Type hints**: Use Pydantic models for validation

### Frontend Patterns
- **Server components**: Default in Next.js App Router
- **Client components**: Add `"use client"` directive when needed
- **API routes**: Use Next.js route handlers in `app/*/route.ts`
- **Type safety**: TypeScript with strict mode
- **Component composition**: Atomic design principles

## Environment Variables

### Backend (`.env`)
Key variables from `api/.env.example`:
- Database: `DB_*` (PostgreSQL connection)
- Redis: `REDIS_*` (cache and queue)
- Storage: `STORAGE_TYPE`, `S3_*`, etc.
- Vector DB: `VECTOR_STORE`, `WEAVIATE_*`, etc.
- Security: `SECRET_KEY`, `CONSOLE_API_URL`, `CORS_ALLOW_ORIGINS`

### Frontend (`.env.local`)
Key variables from `web/.env.example`:
- `NEXT_PUBLIC_DEPLOY_ENV` - DEVELOPMENT or PRODUCTION
- `NEXT_PUBLIC_EDITION` - SELF_HOSTED
- `NEXT_PUBLIC_API_PREFIX` - Backend console API URL
- `NEXT_PUBLIC_PUBLIC_API_PREFIX` - Backend public API URL

## Database Migrations

Using Flask-Migrate (Alembic):
```bash
cd api

# Upgrade to latest
uv run flask db upgrade

# Create new migration
uv run flask db migrate -m "description"

# Downgrade
uv run flask db downgrade
```

## Code Quality

### Backend
- Linter: Ruff (see `api/.ruff.toml`)
- Type checking: mypy (see `api/mypy.ini`)
- Run: Auto-configured in IDE or via `ruff check`

### Frontend
- Linter: ESLint with multiple plugins (see `web/eslint.config.mjs`)
- Type checking: TypeScript compiler
- Pre-commit hooks: Husky + lint-staged (see `web/.husky/`)
- Run: `pnpm run lint` or `pnpm run eslint-fix`

## Contributing Guidelines

See `CONTRIBUTING.md` for:
- How to submit PRs (must link to an issue)
- Code review process
- Bug report requirements (title, description, steps, logs, screenshots)
- Feature request format

**Important**:
- Always create an issue before drafting a PR
- Add tests for new features
- Ensure existing tests pass
- Link issue in PR description with `fixes #<issue_number>`

## Multi-language Support

- Frontend i18n: `web/i18n/` with multiple languages (EN, CN, JA, ES, FR, etc.)
- Backend i18n: Template rendering in `api/templates/`
- Contributing translations: See `web/i18n-config/README.md`

## Deployment Options

1. **Docker Compose** - Quick local/self-hosted deployment
2. **Kubernetes** - Helm charts and YAML manifests available
3. **Cloud Platforms**:
   - AWS (CDK templates)
   - Azure (Terraform)
   - Google Cloud (Terraform)
   - Alibaba Cloud (Computing Nest)

## Security

- Report security issues to: security@dify.ai (not GitHub)
- License: Dify Open Source License (Apache 2.0 based with restrictions)
