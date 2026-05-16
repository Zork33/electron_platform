# Файлы

Файлы хранятся в MinIO, метаданные - в PostgreSQL.

| Компонент | Назначение |
| --- | --- |
| `FileStorage` | Tool поверх adapter MinIO |
| `FileManager` | Высокоуровневые операции upload/download/delete |
| `FileDescriptor` | Описание файлового поля на entity |
| `ImageCropper` | Обработка изображений через Pillow |

## Аватар пользователя

`User.avatar` описан как `FileDescriptor`.

| Настройка | Значение |
| --- | --- |
| FK | `avatar_id` |
| storage part | `PUBLIC` |
| путь | `user/{id}/avatar` |
| расширения | `jpg`, `jpeg`, `png`, `webp` |
| обработка | crop/convert через `ImageCropper` |

```mermaid
sequenceDiagram
    participant API as user avatar route
    participant User as User.upload_avatar()
    participant Cropper as ImageCropper
    participant FM as FileManager
    participant MinIO as MinIO
    participant DB as PostgreSQL

    API->>User: upload_avatar(user_id, file)
    User->>Cropper: process_image(...)
    User->>FM: upload(...)
    FM->>MinIO: put object
    FM->>DB: save file metadata
    User->>DB: update user.avatar_id
    User-->>API: updated User
```

