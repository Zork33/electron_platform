# Быстрый старт

## Запуск

```bash
cp .env_example .env
docker compose up --build
```

Миграции применяются автоматически контейнером `db-migrator` перед стартом backend.

## Сервисы

| Сервис | URL |
| --- | --- |
| Backend API | `http://localhost:8000` |
| Frontend | `http://localhost:8080` |
| MinIO API | `http://localhost:9000` |
| MinIO Console | `http://localhost:9001` |
| PostgreSQL host port | `localhost:5433` |

## Docker Compose

`docker-compose.yml` поднимает:

| Service | Назначение |
| --- | --- |
| `back` | FastAPI backend, порт `8000` |
| `front` | Quasar dev server, порт `8080` |
| `db` | PostgreSQL 17, наружу `5433` |
| `db-migrator` | применяет миграции из `db_migrator` |
| `file-storage` | MinIO, API `9000`, console `9001` |

