# Project Structure

## Root Organization

```
di_lounge/
├── back/              # Backend Python application
├── front/             # Frontend Vue/Quasar application
├── db_migrator/       # Database migration scripts
├── apiRequest/        # HTTP request examples for testing
├── docker-compose.yml # Service orchestration
└── .env              # Shared environment variables
```

## Backend Architecture (`back/src/`)

### Core Layers

The backend follows a layered architecture with dependency injection via ObjectContainer:

#### 1. Object Container (`object_container/`)
Central dependency injection system that manages object lifecycle and storage.
- All major components register themselves in the container
- Supports TTL-based cleanup and statistics
- Thread-safe singleton pattern

#### 2. Lifecycle (`lifecycle/`)
Application lifecycle management and service initialization.
- **Base**: `LifecycleElement` - Abstract base for lifecycle-managed components
- **Handlers**: Service initializers (`db`, `http_server`, `file_storage`, `web_socket`, `tg_bot`, и т.д.)
- Pattern: handler creates adapter, then instrument directly — no factory functions on instrument/adapter classes
- Instruments are retrieved elsewhere via `SomeInstrument.get_from_container("container_id")`

#### 3. API Layer (`api/`)

##### `api/http/`
HTTP API endpoints and routing.
- **Base**: `ApiElement` - Abstract base for API components
- **Routes**: Organized by domain (user, realty_object, file_storage, etc.)
- **Server**: CORS, middleware, exception handling, routing

##### `api/ws/`
WebSocket API — accepts connections, authenticates via JWT query parameter, registers in the `WebSocket` instrument.

##### `api/messenger/`
Точки входа для входящих сообщений внешних каналов (например Telegram). Регистрирует обработчики на инструменте `TgBot`, делегирует в `logic/service` (например `di_lounge_chat_bot`).

#### 4. Data Framework (`data_framework/`)
Shared persistence and CRUD infrastructure used by the logic layer. Domain types subclass presets from `logic/abc/presets/`, which in turn extend `CrudElement`.

**Base**: `CrudElement` — abstract base with:
- CRUD operations (create, get, update, delete, hard_delete) and matching `*_self` instance methods
- Batch variants (`create_batch`, `get_batch`, `update_batch`, etc.) and `get_list`, `count`, `get_id_by_code`, `refresh_self`
- Transaction handling via `_ensure_transaction`
- Optional mixins wired through `__init_subclass__` when `*_mixin_settings` are set on the class
- Direct instantiation forbidden — use `.create()` or `.get()` (and other class methods)

**Configuration**: `StorageSettings` — `table_name` or custom `storage_class`, plus `required_fields` for row validation.

**Mixins** (`data_framework/mixins/`):
- `CrudMixin` — lifecycle hook base (`on_before_create`, `on_after_get`, post-commit hooks, etc.)
- `CatalogMixin` — reference/lookup tables (via `CatalogMixinSettings`)
- `ContainerMixin` — ObjectContainer registration (via `ContainerMixinSettings`)
- `FileMixin` — file attachments (via `FileMixinSettings`)

#### 5. Logic Layer (`logic/`)
Domain models and business logic built on `data_framework`.

**Presets** (`logic/abc/presets/`):
- `Entity` — extends `CrudElement` with default `ContainerMixinSettings` for business entities
- `Catalog` — extends `CrudElement` with catalog + container mixin settings; common fields `code`, `title`

**Organization**:
- `catalog/` — Reference data (country, gender, phone_pattern, etc.)
- `entity/` — Business entities (user, company, realty_object, event, etc.)
- `process/` — Business processes and workflows
- `service/` — Service-layer logic, включая `di_lounge_chat_bot/`

#### 6. System (`system/`) и `configs/`
Системные утилиты и загрузка настроек из окружения.
- `system/` — общие ошибки, окружение (`env_manager/`), прочее
- `configs/` (рядом с `system/` в `back/src/`) — модули `tg_bot`, `postgres_db`, `file_storage`, … возвращают Pydantic-модели для подключений

#### 7. Instrumentarium (`instrumentarium/`)
Reusable infrastructure instruments and adapters. The only layer that services and logic import from (adapters are internal to instrumentarium and must not be imported outside it).

```
instrumentarium/
  instrumentarium_element.py   # InstrumentariumElement — ObjectContainer; wraps __init__ to inject container_id
  config_schema.py             # Pydantic BaseModel `Config` for adapter/instrument connection settings
  messenger/
    models.py                    # Message, ChatUser, content types, InlineKeyboard, CallbackQuery

  adapter/
    abc/                         # Abstract adapter contracts (no ObjectContainer)
      tg_bot/
      postgres_db/
      file_storage/
      web_socket/
      email_sender/
      image_cropper/
      jwt_encoder/
      country_catalog/
      encryptor/
      ...
    tg_bot_ptb/                  # Concrete Telegram (python-telegram-bot)
    postgres_db_asyncpg/         # Concrete PostgreSQL (asyncpg)
    file_storage_minio_py_lib/
    web_socket_fastapi/
    email_sender_fastapi_mail/
    image_cropper_pillow/
    jwt_encoder_py_jwt/
    country_catalog_pycountry/
    ...

  instrument/
    tg_bot/                      # TgBot — Telegram bot instrument
    postgres_db/                 # PostgresDb — query executor, transactions, TableCrud
    file_manager/                # Composite: FileStorage + PostgresDb
    file_storage/
    web_socket/
    image_cropper/
    email_sender/
    user_auth_jwt_manager/
    ...
```

**Key instrumentarium rules:**
- Adapters are internal to instrumentarium — never imported directly by logic/service/api layers
- Services retrieve instruments via `SomeInstrument.get_from_container("id")`
- Configs for instruments/adapters live in `back/src/configs/` (read env vars, return Pydantic `ConnectionConfig` / other config types)

#### 8. Storage Schemas (`storage_schemas/`)
Database schema definitions and sync helpers used by the app.
- `file_storage/` — File storage schemas (parts, trash, etc.)

#### Транспортные модели сообщений (`instrumentarium/messenger/`)

Общие типы для входящих и исходящих сообщений (`Message`, `ChatUser`, типы контента, `CallbackQuery`, клавиатуры). Импорт: `from instrumentarium.messenger.models import Message, TextContent`.

```
instrumentarium/messenger/
  models.py
```

---

### Planned Layers (target architecture)

The following layers are planned as the project grows. Each is designed to become a separate microservice when needed.

#### `messenger/` *(planned)*
Bounded context for all messaging concerns. Will become a separate microservice.

```
messenger/
  incoming/    # Receives transport Message from api/messenger/, routes to logic or neuroperson
  outgoing/    # Called by logic/service or neuroperson to send a message via an instrument
  entity/      # Chat, ChatMessage, ChatParticipant (persistence)
  manager/     # Channel management, statistics, monitoring, cleanup
```

- `incoming/` and `outgoing/` do NOT import each other — no circular dependency
- Logic calls `messenger/outgoing/`, `api/messenger/` calls `messenger/incoming/`
- Persistence is opt-in: services decide whether to save messages
- `ChatParticipant` supports both `user_id` and `neuroperson_id` as participants

#### `neuroperson/` *(planned)*
AI brain layer. Separate microservice candidate.

- Accepts conversation history, generates responses via LLM, calls skills/actions
- Can call `logic/service/` for data retrieval (via skills)
- `logic/` does NOT call `neuroperson/` directly — if needed, a task queue pattern is used: logic creates a task entity, neuroperson monitors and picks it up asynchronously, then calls logic to continue the chain
- Skills: RAG search, reservations, payments, email, etc.

---

### Dependency Direction

```
api/http, api/ws, api/messenger
  → logic/service
    → instrumentarium/instrument
      → instrumentarium/adapter (internal, never imported outside instrumentarium)
```

Планируемые слои `messenger/`, `neuroperson/` и смежные стрелки описаны ниже как целевая архитектура. Зависимости между перечисленными слоями направлены вниз или внутрь, без циклов.

---

### Key Patterns

**ObjectContainer / instrument retrieval**:
```python
# Instruments register themselves in ObjectContainer on instantiation (via InstrumentariumElement)
bot = TgBot("tg_bot_di_lounge", adapter=adapter, title="di_lounge")

# Retrieve anywhere via class method
bot: TgBot = TgBot.get_from_container("tg_bot_di_lounge")
```

**Lifecycle handler pattern** (creates adapter + instrument, no factory functions):
```python
async def create_tg_bot() -> None:
    adapter = TgBotPtb("tg_bot_di_lounge_adapter", config=tg_bot_config.connection())
    bot = TgBot("tg_bot_di_lounge", adapter=adapter, title="di_lounge")
    di_lounge_bot_router.setup(bot)
    await bot.start()
```

**Config pattern** (Pydantic, reads from env):
```python
# configs/tg_bot.py — токен и username бота
# configs/postgres_db.py — DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DB_POOL_*
```

**CrudElement / preset pattern**:
```python
from data_framework.storage_settings import StorageSettings
from logic.abc.presets.entity import Entity

class Event(Entity):
    _storage_settings = StorageSettings(table_name="event")
    title: str
    starts_at: datetime | None = None

# Direct instantiation forbidden
event = await Event.create({"title": "Вечеринка"})
events = await Event.get_list(filters=[], page_number=1, page_count=100)
```

---

## Transport Models (`instrumentarium/messenger/models.py`)

Cross-platform messaging transport models.

| Model | Purpose |
|---|---|
| `MessengerType` | Enum: TELEGRAM, MAX, TUK_TUK |
| `ChatType` | Enum: PRIVATE, GROUP, SUPERGROUP, CHANNEL |
| `ChatUser` | Platform user (external id, username, names) |
| `TextContent` | Text message content |
| `ImageContent` | Image with file_id and optional caption |
| `VideoContent` | Video with file_id and optional caption |
| `VoiceContent` | Voice message with file_id |
| `DocumentContent` | Document with file_id, filename, caption |
| `Content` | Union of content types |
| `Message` | Outgoing/incoming message (chat_id, content, chat_type, from_user, etc.) |
| `CallbackQuery` | Inline button press event |
| `InlineButton` | Single button: text + callback_data or url |
| `InlineKeyboard` | Grid of InlineButton rows |

These models are used for both incoming (received from platform) and outgoing (sent to platform) messages. Fields not applicable to a direction are `None` by default.

---

## Frontend Architecture (`front/src/`)

### Layered Architecture

Follows Feature-Sliced Design principles with path aliases:

#### 1. Entities (`entities/`)
Domain entities with their models, stores, and API clients.
- One folder per entity (user, company, realty-object, etc.)
- Each entity contains: models, composables, API methods
- Path alias: `entities/`

#### 2. Pages (`page/`)
Route-level components and page layouts.
- Organized by feature/domain
- Corresponds to router definitions
- Path alias: `page/`

#### 3. Widgets (`widget/`)
Composite UI components used across pages.
- Reusable feature-specific components
- Path alias: `widget/`

#### 4. Shared (`shared/`)
Cross-cutting concerns and utilities.
- `api/` - HTTP client configuration
- `composable/` - Reusable composition functions
- `lib/` - Utility functions
- `stores/` - Global Pinia stores
- `ui/` - Base UI components
- Path alias: `shared/`

#### 5. Layout (`layout/`)
Application layout templates.
- `MainLayout.vue` - Authenticated user layout
- `AuthLayout.vue` - Authentication pages layout
- Path alias: `layout/`

### Path Aliases

Configured in `quasar.config.ts`:
```typescript
'@': '/src'
layout: '/src/layout'
page: '/src/page'
widget: '/src/widget'
shared: '/src/shared'
```

---

## API Request Examples (`apiRequest/`)

Organized HTTP request files for manual testing:
- `dev-api/` - Development API endpoints
- `user-api/` - User-facing API endpoints
- `external-api/` - Third-party service examples

---

## Naming Conventions

### Backend
- **Files**: snake_case (e.g., `user_auth.py`)
- **Classes**: PascalCase (e.g., `UserAuth`)
- **Functions/Variables**: snake_case (e.g., `get_user_by_id`)
- **Private members**: Leading underscore (e.g., `_storage`)

### Frontend
- **Files**: kebab-case for components (e.g., `user-profile.vue`)
- **Components**: PascalCase (e.g., `UserProfile`)
- **Composables**: camelCase with `use` prefix (e.g., `useUserAuth`)
- **Stores**: camelCase with `use` prefix (e.g., `useUserStore`)

---

## Import Patterns

### Backend
```python
# Absolute imports from src root
from data_framework.crud_element import CrudElement
from data_framework.storage_settings import StorageSettings
from logic.entity.user.entity import User
from instrumentarium.instrument.tg_bot.instrument import TgBot
from instrumentarium.instrument.web_socket.instrument import WebSocket
from instrumentarium.messenger.models import Message, TextContent
```

### Frontend
```typescript
// Use path aliases
import { UserApi } from 'entities/user'
import { Button } from 'shared/ui'
import MainLayout from 'layout/MainLayout.vue'
```

---

## Coding Conventions

### Comments
- Do not write comments in code. Code must be self-explanatory through clear naming.

### Python Modules
- Do not use `__init__.py` files. Use direct imports from the full module path instead.

---

## Configuration Files

### Backend
- `requirements.txt` - Python dependencies
- `Dockerfile` - Container definition
- `.env` — переменные окружения (в т.ч. `TELEGRAM_BOT_DI_LOUNGE_TOKEN`, `TELEGRAM_BOT_DI_LOUNGE_USERNAME`, параметры PostgreSQL `DB_*`)
- `configs/` - Per-service config modules (Pydantic `Config` subclasses reading from env)

### Frontend
- `package.json` - Node dependencies
- `quasar.config.ts` - Quasar framework configuration
- `tsconfig.json` - TypeScript configuration
- `eslint.config.js` - Linting rules
- `.prettierrc.json` - Code formatting rules
