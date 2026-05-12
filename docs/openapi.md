# OpenAPI описание

Backend на `FastAPI` автоматически публикует OpenAPI-схему.

## Где смотреть

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Схема: `http://localhost:8000/openapi.json`

## Как устроено описание

Схема формируется из:

- маршрутов `FastAPI`;
- тегов `APIRouter`;
- Pydantic-моделей запросов и ответов;
- docstring'ов и метаданных приложения.

## Основные теги

- `auth` — вход, регистрация и refresh token;
- `person` — работа с персонами;
- `user` — работа с пользователями и аватарами;
- `file-manager` — файловые операции на уровне приложения;
- `file-storage-file` и `file-storage-part` — операции с хранилищем;
- `contact-info`, `phone-number`, `email`, `tg-acc`, `web-link` — контактные данные;
- `object-container` — служебные данные контейнера объектов;
- `web-socket` — WebSocket-пул и события.

## Ключевые сценарии API

### Авторизация

| Метод | Путь | Назначение |
| --- | --- | --- |
| `POST` | `/user-api/auth/login-confirm-code-start` | Запуск входа по email и отправка кода |
| `POST` | `/user-api/auth/login-confirm-code-finish` | Проверка кода и выдача токена |
| `POST` | `/user-api/auth/registration-confirm-code-start` | Запуск регистрации и отправка кода |
| `POST` | `/user-api/auth/registration-confirm-code-finish` | Завершение регистрации |
| `POST` | `/user-api/auth/access-token-refresh` | Обновление access token |

### Пользователи и персоны

| Метод | Путь | Назначение |
| --- | --- | --- |
| `GET` | `/user-api/user/current-user` | Данные текущего пользователя |
| CRUD | `/user-api/user/*` | Операции с пользователями |
| CRUD | `/user-api/person/*` | Операции с персонами |
| `POST` | `/user-api/person/vector_search` | Векторный поиск по персонам |

### Инфраструктурные разделы

| Метод | Путь | Назначение |
| --- | --- | --- |
| CRUD | `/user-api/file-manager/*` | Управление файлами |
| CRUD | `/user-api/file-storage/file/*` | Работа с файлами в storage |
| CRUD | `/user-api/file-storage/part/*` | Работа с частями файлов |
| CRUD | `/user-api/contact-info/*` | Контактная информация |
| CRUD | `/user-api/phone-number/*` | Телефонные номера |
| CRUD | `/user-api/email/*` | Email-адреса |
| CRUD | `/user-api/tg-acc/*` | Telegram-аккаунты |
| CRUD | `/user-api/web-link/*` | Web-ссылки |

## Формат ошибок

В API используется единый формат ошибок в HTTP-ответе:

```json
{
  "detail": {
    "error_message": "Текст ошибки",
    "error_code": "ERROR_CODE",
    "meta": {}
  }
}
```

## Примечания

- Схема OpenAPI генерируется автоматически, но её качество зависит от полноты тегов и моделей.
- Для более удобной навигации теги приложению заданы явно в `back/src/app.py`.
- При добавлении новых маршрутов желательно сразу указывать `tags` и явные Pydantic-модели запросов и ответов.
