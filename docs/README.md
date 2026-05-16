# Electron Platform Docs

Короткая техническая документация по текущему коду платформы.

Electron Platform - заготовка для web-приложений с backend на FastAPI, frontend на Quasar/Vue, PostgreSQL, MinIO-файловым хранилищем, WebSocket-слоем и расширяемым toolkit для внешних сервисов, включая чат-боты.

## Оглавление

| Раздел | Что внутри |
| --- | --- |
| [Быстрый старт](./quick-start.md) | запуск через Docker Compose, сервисы и порты |
| [Архитектура](./architecture.md) | общая схема, lifecycle backend, runtime container |
| [Backend](./backend.md) | HTTP API, CRUD factory, сущности и lifecycle CRUD |
| [Frontend](./frontend.md) | Quasar/Vue структура, роуты, API clients |
| [Auth](./auth.md) | email auth по коду, JWT, frontend flow |
| [Файлы](./files.md) | MinIO, FileManager, FileDescriptor, аватары |
| [WebSocket](./websocket.md) | endpoint, frontend composable, отправка событий |
| [Toolkit и чат-бот](./toolkit-chat-bot.md) | tools/adapters, Telegram bot, пример подключения |
| [Примеры расширения](./examples.md) | новая сущность, API-вызовы, WS и bot snippets |
| [Ограничения](./limitations.md) | известные ограничения текущей версии |

## Состав репозитория

| Слой | Путь | Назначение |
| --- | --- | --- |
| Backend | `back/src` | FastAPI-приложение, бизнес-логика, CRUD, auth, файлы, WS, toolkit |
| Frontend | `front/src` | Quasar/Vue UI, роутинг, Pinia, API-клиенты |
| Миграции | `db_migrator/main_db` | PostgreSQL-схема через `migrate/migrate` |
| Инфраструктура | `docker-compose.yml` | `back`, `front`, `db`, `db-migrator`, `file-storage` |
| Конфигурация | `.env_example` | переменные окружения для БД, JWT, email, MinIO, Telegram |

