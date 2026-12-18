FROM python:3.12-slim

# print logs straight away (no buffering).
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first, so Docker caches this layer
# and only reinstalls when requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code.
COPY . .

# Apply database migrations, seed demo data if empty, then start the API with uvicorn.
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
