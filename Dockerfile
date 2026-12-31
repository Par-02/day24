# Day 24, Challenge A: one image that runs the API (and the dashboard, see docker-compose.yml).
# Build it:  docker build -t rossmann-assistant .

FROM python:3.13-slim AS build
WORKDIR /build
COPY requirements.lock .
RUN pip install --no-cache-dir --prefix=/install -r requirements.lock

FROM python:3.13-slim
WORKDIR /app
COPY --from=build /install /usr/local
COPY . .
RUN python -m scripts.build_store && python -m scripts.build_sql_db
RUN useradd --create-home appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
