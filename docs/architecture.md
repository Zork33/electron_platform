# Архитектура системы

Ниже приведена схема основных компонентов, ожидаемого workflow и dataflow.

## Основные компоненты

```mermaid
flowchart LR
  U[Пользователь] --> B[Browser]
  B --> F[Frontend\nVue 3 + Quasar]
  F -->|HTTP / JSON| API[Backend API\nFastAPI]
  F <-->|WebSocket| WS[WebSocket pool]

  API --> L[Lifecycle]
  L --> OC[ObjectContainer]
  L --> DB[(PostgreSQL)]
  L --> FS[(MinIO)]
  L --> MAIL[Email sender]
  L --> TG[Telegram Bot]
  L --> JWT[JWT manager]
  L --> IMG[Image cropper]

  API --> LOGIC[logic/*\nentity / process / service]
  LOGIC --> TOOLKIT[toolkit/*\nadapters & tools]
  TOOLKIT --> DB
  TOOLKIT --> FS
  TOOLKIT --> MAIL
  TOOLKIT --> TG
  TOOLKIT --> JWT
  TOOLKIT --> IMG
```

## Ожидаемый workflow

```mermaid
sequenceDiagram
  autonumber
  participant User as Пользователь
  participant Front as Frontend
  participant API as Backend API
  participant Proc as Process layer
  participant DB as PostgreSQL
  participant Mail as Email/OTP
  participant Store as MinIO

  User->>Front: Открывает приложение
  Front->>Front: initAuth()
  Front->>API: GET/POST для проверки сессии
  API->>Proc: Проверка токена и состояния пользователя
  Proc->>DB: Чтение пользователя/сессии
  DB-->>Proc: Данные пользователя
  Proc-->>API: Результат проверки
  API-->>Front: Успешная авторизация или 401

  User->>Front: Начинает вход или регистрацию
  Front->>API: POST /auth/*-confirm-code-start
  API->>Proc: Запуск сценария подтверждения
  Proc->>Mail: Отправка кода подтверждения
  Proc->>DB: Сохранение заявки/кода
  API-->>Front: confirmation_token + expires_at

  User->>Front: Вводит код подтверждения
  Front->>API: POST /auth/*-confirm-code-finish
  API->>Proc: Завершение сценария
  Proc->>DB: Проверка кода, выдача токена
  Proc-->>API: access_token + session info
  API-->>Front: Успешный вход

  User->>Front: Загружает файл или аватар
  Front->>API: Upload request
  API->>Store: Запись файла
  API->>DB: Запись метаданных
  API-->>Front: Ссылка или сущность файла
```

## Dataflow

```mermaid
flowchart TD
  R[HTTP request] --> V[Валидация Pydantic]
  V --> C[Controller / Router]
  C --> P[Process / Service]
  P --> E[Entity / Domain model]
  E --> A[Adapter / Toolkit]
  A --> D[(PostgreSQL)]
  A --> S[(MinIO)]
  A --> M[Mail / Telegram / JWT]
  A --> W[WebSocket]
  D --> P
  S --> P
  M --> P
  W --> F[Event push to client]
  P --> C
  C --> X[HTTP response]
```

## Ключевые принципы

- Сначала запрос проходит через HTTP-слой и валидацию моделей.
- Прикладной сценарий не должен напрямую зависеть от инфраструктурного клиента.
- Внешние системы доступны через адаптеры и инструменты в `toolkit`.
- Состояние прикладных объектов управляется через `ObjectContainer`.
- WebSocket используется для событий, где нужен push-канал, а не только request/response.
