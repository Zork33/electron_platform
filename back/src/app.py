from object_container.object_container import ObjectContainer
ObjectContainer.initialize()

from fastapi import FastAPI
from lifecycle.element import Lifecycle

lifecycle = Lifecycle("lifecycle")
lifespan = lifecycle.get_lifespan()

openapi_tags = [
    {
        "name": "auth",
        "description": "Сценарии авторизации: старт и завершение регистрации и входа, обновление access token.",
    },
    {
        "name": "person",
        "description": "CRUD и поиск персон.",
    },
    {
        "name": "user",
        "description": "CRUD пользователей, текущий пользователь и операции с аватаром.",
    },
    {
        "name": "file-manager",
        "description": "Управление файлами на уровне приложения.",
    },
    {
        "name": "file-storage-file",
        "description": "Операции с файлами в файловом хранилище.",
    },
    {
        "name": "file-storage-part",
        "description": "Операции с частями файлового хранилища.",
    },
    {
        "name": "contact-info",
        "description": "Контактная информация пользователя.",
    },
    {
        "name": "phone-number",
        "description": "Телефонные номера пользователя.",
    },
    {
        "name": "email",
        "description": "Email-адреса пользователя.",
    },
    {
        "name": "tg-acc",
        "description": "Telegram-аккаунты пользователя.",
    },
    {
        "name": "web-link",
        "description": "Веб-ссылки пользователя.",
    },
    {
        "name": "object-container",
        "description": "Системные сведения о контейнере объектов.",
    },
    {
        "name": "web-socket",
        "description": "Управление WebSocket-пулом и служебными событиями.",
    },
]

app = FastAPI(
    title="Electron Platform API",
    description=(
        "API платформы Electron Platform. "
        "Схема генерируется автоматически из FastAPI, Pydantic-моделей и тегов маршрутов."
    ),
    version="0.0.1",
    lifespan=lifespan,
    openapi_tags=openapi_tags,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

lifecycle.after_start(app)
