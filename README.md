# LangChain Document Processing API

AI Knowledge Base API приймає документи,  “читає” їх за допомогою AI,  дозволяє ставити питання до цих документів і отримувати відповіді на основі їхнього змісту.


## Установка

### 1. Клонування репозиторію

```bash
git clone https://github.com/vakt159/lang_chain_test
cd lang_chain
```

### 2. Створення віртуального середовища

```bash
python -m venv venv
```

### 3. Активація віртуального середовища

**На Windows:**
```bash
venv\Scripts\activate
```

**На macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Установка залежностей

```bash
pip install -r requirements.txt
```

### 5. Налаштування змінних середовища

Створіть файл `.env` у корені проєкту, скопіюйте туди вміст файлу `.env.sample` та заповніть відповідні значення:

```env
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_HOST=
POSTGRES_DB_PORT=
POSTGRES_DB=
JWT_SIGNING_ALGORITHM=
ACCESS_TOKEN_EXPIRE_MINUTES=
REFRESH_TOKEN_EXPIRE_DAYS=
SECRET_KEY=
DATABASE_URL_ASYNC=
CELERY_BROKER_URL=
TOKEN_CLEANUP_INTERVAL=
GROQ_API_KEY=
```

## Запуск проєкту


```bash
docker-compose up -d
```

Цей командой запустяться всі необхідні сервіси:
- PostgreSQL з pgvector
- Redis
- FastAPI веб-сервер
- Celery Worker
- Celery Beat (для планування завдань)

Сервер буде доступний за адресою: `http://localhost:8000`


##  Архітектура

### Компоненти системи

#### 1. **FastAPI Backend**
   - REST API для аутентифікації та управління документами
   - JWT-токени для безпечного доступу
   - Обробники запитів

#### 2. **База даних (PostgreSQL)**
   - Зберігання користувачів та документів
   - Векторне сховище для вбудовувань документів (pgvector)
   - Сегментація документів для векторного пошуку

#### 3. **Redis**
   - Кеш для моделей LLM та вбудовувань
   - Broker для Celery завдань

#### 4. **Celery Worker**
   - Індексація документів(завантаження, розбиття на chunks, створити embeddings, записує їх у Vector DB, оновлює статус документа)

#### 5. **LangChain + Groq LLM**
   - Document loaders
   - Text splitting
   - Embeddings
   - Vector retrieval
   - LLM interaction


##  API Документація

### Аутентифікація

#### Реєстрація користувача

```
POST /api/v1/auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response: 200 OK
{
  "id": 1,
  "email": "user@example.com",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Вхід користувача

```
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response: 200 OK
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Управління документами

#### Завантаження документа

```
POST /documents
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: <file>

Response: 200 OK
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing"
}
```

#### Отримання всіх документів користувача

```
GET /documents
Authorization: Bearer <access_token>

Response: 200 OK
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "document.pdf",
    "status": "completed",
    "chunks": 45,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

#### Видалення документа

```
DELETE /documents/{document_id}
Authorization: Bearer <access_token>

Response: 200 OK
{
  "deleted": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Question-Answering

#### Запит до документів

```
POST /ask
Content-Type: application/json

{
  "question": "Які основні положення контракту?",
  "document_ids": [
    "550e8400-e29b-41d4-a716-446655440000"
  ]
}

Response: 200 OK
{
  "answer": "...",
  "source_documents": [
    {
      "id": "chunk_123",
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "document_name": "document.pdf",
      "text": "..."
    }
  ]
}
```
