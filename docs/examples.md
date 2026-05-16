# Примеры расширения

## Добавить сущность `Project`

Миграция:

```sql
CREATE TABLE project (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP NOT NULL DEFAULT now(),
    updated_at TIMESTAMP NOT NULL DEFAULT now(),
    deleted_at TIMESTAMP NULL,
    title TEXT NOT NULL,
    description TEXT NULL
);
```

Entity:

```python
from logic.abc.presets.entity import Entity
from data_framework.storage_settings import StorageSettings


class Project(Entity):
    _storage_settings = StorageSettings(table_name="project")

    title: str
    description: str | None = None
```

Router:

```python
from api.http.factory.factory import Factory
from logic.entity.project.entity import Project

router = Factory.create_logic_element_crud_router(
    logic_element_class=Project,
    prefix="",
    tags=["project"],
)
```

Подключение:

```python
from .project.router import router as project_router

router.include_router(project_router, prefix="/project")
```

Frontend client:

```ts
import { BaseCrudClient } from '../base'
import { devApi } from '@/boot/axios'

export interface Project {
  id: number
  title: string
  description: string | null
}

export interface CreateProjectRequest {
  title: string
  description?: string | null
}

export const projectApi = new BaseCrudClient<
  Project,
  CreateProjectRequest,
  Partial<CreateProjectRequest>
>(devApi, '/user-api/project')
```

## Создать персону через API

```bash
curl -X POST http://localhost:8000/user-api/person \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Анна","last_name":"Смирнова","description":"Тестовая запись"}'
```

## Получить список персон

```bash
curl "http://localhost:8000/user-api/person?limit=10&offset=0"
```

## Подписаться на WS-событие

```ts
const ws = useWebSocket()
ws.connect()
ws.on('project.updated', (event) => {
  console.log(event)
})
```

## Отправить WS-событие пользователю

```python
from toolkit.tool.web_socket.tool import WebSocket

ws = WebSocket.get_from_container("web_socket")
await ws.send_to_user(1, {
    "type": "project.updated",
    "project_id": 42,
})
```

## Написать простой чат-бот сценарий

```python
async def help_handler(message: Message) -> None:
    await bot.send(Message(
        chat_id=message.chat_id,
        content=TextContent(
            "/start - начать\n"
            "/help - помощь\n"
            "Напишите текст, и бот повторит его."
        ),
    ))

bot.add_command_handler("help", help_handler)
```

