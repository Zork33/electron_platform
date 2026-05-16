# Frontend

Frontend использует:

| Технология | Где |
| --- | --- |
| Vue 3 | `front/src/**/*.vue` |
| Quasar | layouts, pages, UI |
| Vue Router | `front/src/router/routes.ts` |
| Pinia | `front/src/shared/stores` |
| Axios | `front/src/boot/axios.ts` |
| API clients | `front/src/shared/api` |

## Основные маршруты

| Route | Страница |
| --- | --- |
| `/auth` | выбор входа/регистрации |
| `/auth/login` | вход |
| `/auth/register` | регистрация |
| `/person` | список персон |
| `/person/:id` | карточка персоны |
| `/user` | список пользователей |
| `/system/file-manager` | файловый менеджер |
| `/system/file-storage` | части файлового хранилища |
| `/system/object-container` | runtime-контейнер |
| `/system/ws-pool` | WebSocket-пул |

## API client

Базовый CRUD-клиент:

```ts
export class BaseCrudClient<TEntity, TCreateDTO, TUpdateDTO> {
  list(params?: ListParams): Promise<TEntity[]>
  getById(id: number): Promise<TEntity>
  create(data: TCreateDTO): Promise<TEntity>
  update(id: number, data: TUpdateDTO): Promise<TEntity>
  deleteById(id: number): Promise<TEntity>
}
```

Пример использования `personApi`:

```ts
import { personApi } from '@/shared/api/person'

const created = await personApi.create({
  first_name: 'Иван',
  last_name: 'Петров',
  birth_date: '1990-01-15',
})

const persons = await personApi.list({
  limit: 20,
  offset: 0,
  order_by: 'id',
  order_direction: 'desc',
})

await personApi.update(created.id, { description: 'VIP-клиент' })
```

