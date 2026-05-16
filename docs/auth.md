# Auth

Frontend использует email-based auth через подтверждающий код.

| Шаг | Endpoint |
| --- | --- |
| Начать регистрацию | `POST /user-api/auth/registration-confirm-code-start` |
| Завершить регистрацию | `POST /user-api/auth/registration-confirm-code-finish` |
| Начать вход | `POST /user-api/auth/login-confirm-code-start` |
| Завершить вход | `POST /user-api/auth/login-confirm-code-finish` |
| Обновить access token | `POST /user-api/auth/access-token-refresh` |
| Текущий пользователь | `GET /user-api/user/current-user` |

Frontend хранит access token через `shared/stores/authStore.ts` и cookie helpers, а `useAuth()` инкапсулирует сценарии входа/регистрации.

```mermaid
sequenceDiagram
    participant UI as LoginPage/useAuth
    participant API as Backend
    participant Email as Email sender
    participant Store as Pinia authStore

    UI->>API: login-confirm-code-start(email)
    API->>Email: send confirmation code
    API-->>UI: confirmation_token, expires_at
    UI->>Store: saveConfirmationToken()
    UI->>API: login-confirm-code-finish(token, code)
    API-->>UI: access_token, expires_at
    UI->>Store: saveAccessToken()
    UI->>API: current-user
```

