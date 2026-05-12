# Инфраструктура

В проекте инфраструктура оформлена как набор сервисов и утилит вокруг приложения.

## Docker Compose

Файл `docker-compose.yml` поднимает:

- `db` — PostgreSQL 17;
- `db-migrator` — применение SQL-миграций;
- `file-storage` — MinIO;
- `back` — backend на `FastAPI`;
- `front` — frontend на `Quasar`.

## Сервис базы данных

`db` использует PostgreSQL 17 Alpine.

Параметры берутся из `.env`:

- пользователь;
- пароль;
- имя базы.

Для контейнера настроен healthcheck, чтобы миграции и backend стартовали только после готовности БД.

## Миграции

Папка `db_migrator` содержит:

- SQL-миграции для основной базы;
- скрипт `migrate-postgresql.sh`;
- утилиту `renum.py` для перенумерации файлов миграций.

Сервис `db-migrator`:

1. ждёт готовности PostgreSQL;
2. запускает `migrate`;
3. применяет `main_db up` автоматически при старте.

## Файловое хранилище

`file-storage` поднимает MinIO с двумя портами:

- `9000` — S3-compatible API;
- `9001` — web console.

Данные хранятся в отдельном volume.

## Запуск

Перед стартом нужно подготовить `.env` на основе `.env_example`.

После этого стек поднимается командой:

```bash
docker compose up --build
```

## Порты

- Backend: `8000`
- Frontend: `8080`
- PostgreSQL: `5433`
- MinIO API: `9000`
- MinIO Console: `9001`
