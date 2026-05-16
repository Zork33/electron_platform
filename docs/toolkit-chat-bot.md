# Toolkit и чат-бот

Toolkit разделяет абстракцию сервиса и конкретную реализацию.

| Тип | Пример |
| --- | --- |
| Abstract tool | `ChatBot` |
| Tool | `TelegramBot` |
| Abstract adapter | `toolkit.adapter.abc.telegram_bot.*` |
| Adapter | `TelegramBotPtb` |

`Tool` и `Adapter` наследуются от `ToolkitElement`, поэтому при создании автоматически попадают в `ObjectContainer`:

```python
adapter = TelegramBotPtb("telegram_bot_adapter", config)
bot = TelegramBot("telegram_bot", adapter=adapter, title="Support bot")

same_bot = TelegramBot.get_from_container("telegram_bot")
```

## Telegram чат-бот

В коде уже есть:

| Компонент | Путь |
| --- | --- |
| Абстракция чат-бота | `back/src/toolkit/tool/abc/chat_bot/tool.py` |
| Telegram tool | `back/src/toolkit/tool/telegram_bot/tool.py` |
| PTB adapter | `back/src/toolkit/adapter/telegram_bot_ptb` |
| Общие message models | `back/src/toolkit/abc/messenger/models.py` |
| Telegram config | `back/src/configs/telegram_bot.py` |

Важно: текущий `Lifecycle` не вызывает создание Telegram bot. Чтобы бот стартовал вместе с приложением, нужно добавить lifecycle handler по аналогии с БД, WS и email.

## Пример handler

```python
# back/src/lifecycle/handlers/telegram_bot.py
from configs import telegram_bot as telegram_bot_config
from toolkit.abc.messenger.models import Message, TextContent
from toolkit.adapter.telegram_bot_ptb.adapter import TelegramBotPtb
from toolkit.tool.telegram_bot.tool import TelegramBot


async def create_telegram_bot() -> TelegramBot:
    adapter = TelegramBotPtb(
        "telegram_bot_adapter",
        config=telegram_bot_config.connection(),
    )
    bot = TelegramBot(
        "telegram_bot",
        adapter=adapter,
        title="Electron Platform Bot",
    )

    async def start_handler(message: Message) -> None:
        await bot.send(Message(
            chat_id=message.chat_id,
            content=TextContent("Привет. Я бот Electron Platform."),
            reply_to_message_id=message.message_id,
        ))

    async def echo_handler(message: Message) -> None:
        text = message.content.text if isinstance(message.content, TextContent) else ""
        await bot.send(Message(
            chat_id=message.chat_id,
            content=TextContent(f"Вы написали: {text}"),
            reply_to_message_id=message.message_id,
        ))

    bot.add_command_handler("start", start_handler)
    bot.add_message_handler(echo_handler)
    await bot.start()
    return bot


async def stop_telegram_bot() -> None:
    bot = TelegramBot.get_from_container("telegram_bot")
    await bot.stop()
    await bot.shutdown()
```

## Подключение в Lifecycle

```python
from .handlers.telegram_bot import create_telegram_bot, stop_telegram_bot


class Lifecycle(LifecycleElement):
    async def startup(self):
        ...
        await create_telegram_bot()

    async def shutdown(self):
        await stop_telegram_bot()
        await stop_web_socket()
        await disconnect_db()
        await stop_object_container_cleanup()
```

## Отправка сообщения из бизнес-кода

```python
from toolkit.abc.messenger.models import Message, TextContent
from toolkit.tool.telegram_bot.tool import TelegramBot

bot = TelegramBot.get_from_container("telegram_bot")
await bot.send(Message(
    chat_id=123456789,
    content=TextContent("Заявка создана"),
))
```

## Конфигурация Telegram

`configs/telegram_bot.py` сейчас читает:

```python
TELEGRAM_BOT_DI_LOUNGE_TOKEN
TELEGRAM_BOT_DI_LOUNGE_USERNAME
```

А `.env_example` содержит:

```env
TELEGRAM_BOT_ELECTRON_PLATFORM_USERNAME=[YOUR_TELEGRAM_BOT_USERNAME]
TELEGRAM_BOT_ELECTRON_PLATFORM_TOKEN=[YOUR_TELEGRAM_BOT_TOKEN]
```

Перед включением бота нужно привести имена переменных к одному варианту.

