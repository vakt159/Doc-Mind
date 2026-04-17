FROM python:3.13.12-slim

WORKDIR /app

COPY requirements.txt .

RUN apt-get update && apt-get install -y build-essential libpq-dev gcc && apt-get clean && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

ENV PYTHONPATH=/app

EXPOSE 8000

# Wait for DB and run migrations before starting uvicorn
CMD python wait_for_db.py && alembic upgrade head && exec uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload