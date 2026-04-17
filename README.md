# LangChain Document Processing API

AI Knowledge Base API приймає документи, “читає” їх за допомогою AI, дозволяє ставити питання до документів і отримувати відповіді на основі їхнього змісту.

## Швидкий початок

### 1. Клонування репозиторію

```bash
git clone https://github.com/vakt159/lang_chain_test.git
cd lang_chain_test
```

### 2. Запуск через Docker Compose

```bash
docker-compose up -d
```

#### Після запуску

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

### 3. Необхідні змінні середовища

У проєкті використовується:

- `DATABASE_URL_ASYNC`
- `CELERY_BROKER_URL`
- `GROQ_API_KEY`
- `SECRET_KEY`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_DB_PORT`
- `POSTGRES_DB`

> У `docker-compose.yml` вже є приклад базових значень для PostgreSQL та Redis.


## Архітектура

Система складається з:

- **FastAPI backend** - REST API для авторизації, документів та AI-запитів
- **PostgreSQL + pgvector** - зберігання документів, користувачів та векторних репрезентацій
- **Redis** - брокер для Celery та кеш
- **Celery worker** - обробка документів у фоновому режимі
- **LangChain + Groq LLM** - створення embeddings, пошук релевантних сегментів та генерація відповідей

## API документація

Усі маршрути мають префікс: `/api/v1`.

### Аутентифікація

#### Реєстрація

```http
POST /api/v1/auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Логін

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Оновлення токена

```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "<refresh_token>"
}
```

### Документи

#### Завантаження документа

```http
POST /api/v1/documents
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: <file>
```

#### Список документів

```http
GET /api/v1/documents
Authorization: Bearer <access_token>
```

#### Видалення документа

```http
DELETE /api/v1/documents/{document_id}
Authorization: Bearer <access_token>
```

#### Підсумок документа

```http
GET /api/v1/summary?document_id=<document_id>
Authorization: Bearer <access_token>
```

### Запитання до документів

```http
POST /api/v1/ask
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "question": "What is the main topic of the document?",
  "document_ids": [
    "550e8400-e29b-41d4-a716-446655440000"
  ]
}
```

Відповідь:

```json
{
  "answer": "...",
  "sources": [
    {
      "document": "document.pdf",
      "chunk_id": "..."
    }
  ]
}
```

## Примітки

- Підтримувані формати файлів: `.pdf`, `.md`, `.txt`
- Завантажені файли зберігаються в директорії `uploads`
- Celery обробляє документи у фоновому режимі
- Фронтенд підключається до backend за адресою `http://localhost:8000`
