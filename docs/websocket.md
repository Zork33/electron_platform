# WebSocket

Backend endpoint: `GET /ws?token=<access_token>`.

Frontend composable: `front/src/shared/composable/useWebSocket.ts`.

| Функция | Описание |
| --- | --- |
| `connect()` | открывает WS, если есть access token |
| `disconnect()` | закрывает соединение без reconnect |
| `on(type, handler)` | подписывает handler на тип сообщения |
| `send(data)` | отправляет JSON, если сокет открыт |
| ping/pong | backend шлёт `{ "type": "ping" }`, frontend отвечает `{ "type": "pong" }` |

## Использование во Vue

```ts
import { onMounted, onUnmounted } from 'vue'
import { useWebSocket } from '@/shared/composable/useWebSocket'

const ws = useWebSocket()

onMounted(() => {
  ws.connect()

  const off = ws.on('notification', (payload) => {
    console.log('notification', payload)
  })

  onUnmounted(() => {
    off()
    ws.disconnect()
  })
})
```

## Отправка с backend

```python
from toolkit.tool.web_socket.tool import WebSocket

ws = WebSocket.get_from_container("web_socket")
await ws.send_to_user(user_id=1, payload={
    "type": "notification",
    "message": "Данные обновлены",
})
```

