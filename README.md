# FastAPI + GraphQL CRUD

Учебный пример GraphQL CRUD для сущности `Article` с JWT access-token и проверкой пермишенов.

Код разделен по модулям, чтобы структура была ближе к FastAPI best practices, а не вся логика лежала в одном `main.py`.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Альтернативный запуск напрямую из пакета:

```bash
uvicorn app.main:app --reload
```

GraphQL IDE будет доступна на `http://127.0.0.1:8000/graphql`.

## Структура

```text
app/
  main.py                 # сборка FastAPI-приложения и подключение роутеров
  db.py                   # подключение SQLite и создание таблиц
  core/config.py          # настройки: SECRET_KEY, DATABASE_PATH, JWT config
  auth/
    router.py             # /auth/token и /users/me
    schemas.py            # Pydantic-схемы Token/User
    security.py           # JWT, OAuth2 bearer, current_user
    users.py              # тестовые пользователи и проверка пароля
  articles/
    models.py             # внутренняя модель ArticleRecord
    repository.py         # CRUD-операции с SQLite
  graphql/
    context.py            # прокидывает access-token/current_user в resolvers
    permissions.py        # проверки прав пользователя
    router.py             # GraphQLRouter
    schema.py             # Query/Mutation resolvers
    types.py              # Strawberry types и inputs
    utils.py              # валидация id и текстовых полей
main.py                   # совместимый entrypoint для uvicorn main:app
```

## Тестовые пользователи

| Логин | Пароль | Права |
| --- | --- | --- |
| `admin` | `admin123` | read, create, update/delete own, update/delete any |
| `student` | `student123` | read, create, update/delete own |

## Получить access-token

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=student&password=student123"
```

В GraphQL-запросах передавайте заголовок:

```text
Authorization: Bearer <access_token>
```

## Примеры GraphQL

Создать статью:

```graphql
mutation {
  createArticle(data: {title: "GraphQL homework", body: "CRUD with permissions"}) {
    id
    title
    body
    authorUsername
    createdAt
    updatedAt
  }
}
```

Получить список:

```graphql
query {
  articles {
    id
    title
    body
    authorUsername
  }
}
```

Получить одну статью:

```graphql
query {
  article(articleId: "1") {
    id
    title
    body
    authorUsername
  }
}
```

Обновить статью:

```graphql
mutation {
  updateArticle(
    articleId: "1"
    data: {title: "Updated title", body: "Updated body"}
  ) {
    id
    title
    body
    updatedAt
  }
}
```

Удалить статью:

```graphql
mutation {
  deleteArticle(articleId: "1")
}
```

## Безопасность

Все resolver-ы CRUD требуют access-token. Проверки:

- `articles:read` для чтения списка и одной записи.
- `articles:create` для создания.
- `articles:update:own` или `articles:update:any` для обновления.
- `articles:delete:own` или `articles:delete:any` для удаления.

`student` может изменять и удалять только свои статьи. `admin` может изменять и удалять любые статьи.
