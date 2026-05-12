# Technology Stack

## Backend

### Core Framework
- **FastAPI** - Modern async Python web framework
- **Uvicorn** - ASGI server
- **Python 3.14** - Runtime environment

### Key Libraries
- **Pydantic** (>=2.12.0) - Data validation and settings management
- **asyncpg** - Async PostgreSQL driver
- **httpx** - Async HTTP client
- **PyJWT** (2.8.0) - JWT token handling
- **cryptography** (>=39.0.0) - Security and encryption

### External Services Integration
- **qdrant-client** - Vector database for AI/ML features
- **openai** - AI embeddings and processing
- **minio** (>=7.2.0) - S3-compatible file storage
- **dadata** - Russian address resolution service
- **python-telegram-bot** - Telegram bot integration

### Utilities
- **Pillow** - Image processing
- **fastapi_mail** (1.4.1) - Email functionality
- **python-multipart** - File upload handling

## Frontend

### Core Framework
- **Vue 3** (3.4.18) - Progressive JavaScript framework
- **Quasar** (2.16.0) - Vue component framework
- **TypeScript** (5.5.3) - Type-safe JavaScript

### State & Routing
- **Pinia** (3.0.4) - State management
- **Vue Router** (4.0.12) - Client-side routing

### Build Tools
- **Vite** - Fast build tool and dev server
- **@quasar/app-vite** (2.1.0) - Quasar CLI with Vite

### Utilities
- **axios** (1.2.1) - HTTP client
- **marked** (17.0.1) - Markdown parser

## Infrastructure

### Databases
- **PostgreSQL 17** (Alpine) - Primary relational database
- **Qdrant** - Vector database for embeddings
- **MinIO** - Object storage for files

### Containerization
- **Docker** & **Docker Compose** - Container orchestration
- **migrate/migrate** (v4.17.1) - Database migrations

## Common Commands

### Project Setup
```bash
# Start all services
docker compose up

# Access frontend container
docker exec -it aprope-front bash

# Install frontend dependencies (inside container)
yarn

# Start frontend dev server (inside container)
quasar dev
```

### Backend Development
```bash
# Backend runs automatically via Docker on port 8000
# Hot reload enabled via uvicorn --reload
```

### Database Migrations
```bash
# See db_migrator/readme.md for detailed migration commands
# Migrations run via migrate/migrate container
```

### Frontend Development
```bash
# Development server (inside container)
quasar dev  # Runs on port 8080

# Linting
yarn lint

# Format code
yarn format

# Build for production
quasar build
```

## Port Mapping
- **8000** - Backend API (FastAPI)
- **8080** - Frontend dev server (Quasar)
- **5433** - PostgreSQL (mapped from 5432)
- **6333/6334** - Qdrant vector database
- **9000/9001** - MinIO file storage

## Environment Configuration
- Backend: `back/.env` (mounted to container)
- Root `.env` file shared across services
- Frontend: Environment variables configured in `quasar.config.ts`
