# Backend

## HTTP API

Все пользовательские HTTP-роуты подключаются под `/user-api`, dev-роуты - под `/dev-api`.

```mermaid
flowchart TD
    Router[api/http/server/router.py]
    Router --> UserApi[/user-api/]
    Router --> DevApi[/dev-api/]

    UserApi --> Auth[/auth/]
    UserApi --> Person[/person/]
    UserApi --> User[/user/]
    UserApi --> FileStorage[/file-storage/]
    UserApi --> FileManager[/file-manager/]
    UserApi --> Contacts[/contact-info, phone, email, tg, web-link/]

    DevApi --> OC[/object-container/]
    DevApi --> DevFS[/file-storage/part/]
    DevApi --> WS[/web-socket/]
```

## CRUD API

`Factory.create_logic_element_crud_router()` создаёт стандартные операции:

| Метод | URL | Действие |
| --- | --- | --- |
| `GET` | `/user-api/person` | список |
| `GET` | `/user-api/person/{id}` | чтение |
| `POST` | `/user-api/person` | создание |
| `PUT` | `/user-api/person/{id}` | обновление |
| `DELETE` | `/user-api/person/{id}` | soft delete |

Список поддерживает `limit`, `offset`, `order_by`, `order_direction`, `include_deleted`, `filters`.

```http
GET /user-api/person?limit=20&offset=0&order_by=id&order_direction=desc
```

```http
GET /user-api/person?filters=[{"field":"first_name","operator":"ILIKE","value":"%Иван%"}]
```

```bash
curl -X POST http://localhost:8000/user-api/person \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Иван","last_name":"Петров","birth_date":"1990-01-15"}'
```

## Бизнес-сущности

Сущность наследуется от `Entity`, а `Entity` наследуется от `CrudElement`.

```python
from datetime import date
from logic.abc.presets.entity import Entity
from data_framework.storage_settings import StorageSettings


class Person(Entity):
    _storage_settings = StorageSettings(table_name="person")

    first_name: str
    last_name: str | None = None
    middle_name: str | None = None
    birth_date: date | None = None
    gender_id: int | None = None
    description: str | None = None
```

Чтобы добавить новую простую сущность:

1. Создать таблицу миграцией в `db_migrator/main_db`.
2. Создать класс в `back/src/logic/entity/<name>/entity.py`.
3. Указать `_storage_settings = StorageSettings(table_name="...")`.
4. Описать поля через type annotations.
5. Подключить router через `Factory.create_logic_element_crud_router()`.
6. Добавить router в `api/http/routes/user_api/router.py`.
7. Добавить frontend API client и страницу при необходимости.

## CRUD lifecycle

```mermaid
sequenceDiagram
    participant API as FastAPI route
    participant Entity as CrudElement subclass
    participant Mixin as Active mixins
    participant Storage as TableCrud/UserStorage
    participant DB as SqlDb

    API->>Entity: create(data)
    Entity->>Mixin: on_before_create(data)
    Entity->>DB: open transaction
    Entity->>Storage: create(data, tx)
    Storage->>DB: INSERT ... RETURNING
    Entity->>Entity: _populate_from_data(result)
    Entity->>Mixin: on_after_create(instance, tx)
    Entity->>DB: commit
    Entity->>Mixin: on_post_commit_create(instance)
    Entity-->>API: instance
```

`CrudElement` запрещает прямое создание объекта через `Person()`. Используются фабричные методы:

```python
person = await Person.create({"first_name": "Иван"})
person = await Person.get(1)
persons = await Person.get_list(page_count=100, page_number=1)
person = await Person.update(1, {"description": "Клиент"})
await Person.delete(1)
```

