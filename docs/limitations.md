# Ограничения текущей версии

| Область | Состояние |
| --- | --- |
| Telegram bot | toolkit есть, но lifecycle-интеграция не подключена |
| Vector search | endpoint у `Person` есть, но реализацию `Person.vector_search()` нужно проверять/добавлять отдельно |
| Тесты | frontend script `test` пока заглушка |
| Документация API | OpenAPI доступен из FastAPI, отдельная спецификация в репозитории не заведена |
| Env для Telegram | имена в `.env_example` и `configs/telegram_bot.py` отличаются |

