# Архитектура

```mermaid
flowchart LR
    User[Пользователь] --> Front[Quasar/Vue frontend]
    Front -->|HTTP /user-api| Back[FastAPI backend]
    Front -->|WebSocket /ws?token=...| Back
    Back --> DB[(PostgreSQL)]
    Back --> MinIO[(MinIO)]
    Back --> Email[Email sender]
    Back --> Bot[Telegram bot adapter]
    Migrator[db-migrator] --> DB
```

## Базовые компоненты

| Компонент | Что делает |
| --- | --- |
| `Lifecycle` | Последовательно инициализирует окружение, БД, файловое хранилище, инструменты и роуты |
| `ObjectContainer` | Runtime-контейнер для singleton-like объектов: БД, файловый менеджер, WS, adapters/tools |
| `ToolkitElement` | Автоматически регистрирует tool/adapter в `ObjectContainer` по `container_id` |
| `CrudElement` | Базовый класс бизнес-сущностей с `create/get/list/update/delete` |
| `Factory` | Генерирует FastAPI CRUD-router из `CrudElement` |
| Mixins | Расширяют CRUD жизненный цикл: контейнер, каталоги, файлы |

## Запуск backend

Точка входа: `back/src/app.py`.

```mermaid
sequenceDiagram
    participant App as app.py
    participant LC as Lifecycle
    participant OC as ObjectContainer
    participant DB as SqlDb
    participant FS as FileStorage/MinIO
    participant HTTP as HTTP/WS routes

    App->>OC: ObjectContainer.initialize()
    App->>LC: Lifecycle("lifecycle")
    App->>LC: get_lifespan()
    LC->>OC: start_object_container_cleanup()
    LC->>LC: load_env()
    LC->>DB: connect_db()
    LC->>FS: connect_file_storage()
    LC->>FS: sync_file_storage_parts()
    LC->>LC: create_file_manager(), image_cropper, email_sender, jwt_manager
    LC->>LC: create_web_socket()
    LC->>HTTP: http_web_server(app), ws_server(app)
```

Порядок startup в `Lifecycle.startup()`:

1. Запускается очистка `ObjectContainer`.
2. Загружается окружение через `EnvManager`.
3. Создаётся и проверяется подключение к PostgreSQL.
4. Создаётся MinIO file storage и синхронизируются storage parts.
5. Создаются `FileManager`, `ImageCropper`, `EmailSender`, `UserAuthJwtManager`.
6. Создаётся WebSocket tool.
7. После создания FastAPI app подключаются HTTP и WS роуты.

