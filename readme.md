# Base setup for fastapi

This is a base project for fast api it includes following features

## Features

- Authentication with JWT
- Authorization
- User / Role / Permission crud
- Custom logger
- Docker file
- RAG with PgVector (PostgreSQL + pgvector extension)

## Local setup with Docker Compose (recommended)

**Prerequisites:** Docker and Docker Compose.

Docker Compose runs **Postgres (with pgvector)** and the **backend** in containers. The backend waits for Postgres to be healthy before starting.

1. **Clone and go to the project directory**

   ```bash
   git clone <your-repo-url>
   cd run-yeah-be
   ```

2. **Create a `.env` file** in the project root (do not commit secrets). The backend container reads this. At minimum add:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   ```

   Compose sets `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DB_NAME` for the backend automatically. Add others as needed (e.g. `JWT_SECRET_KEY`, `JWT_REFRESH_SECRET_KEY`, `CORS_ORIGINS`). See **Environment Variables** below.  
   If `.env` is missing, create an empty file or one with only `GEMINI_API_KEY=...` so `docker compose` does not fail.

3. **Start Postgres and the backend**

   ```bash
   docker compose up -d
   ```

   This builds the backend image, starts Postgres, then starts the backend. API is at **http://localhost:8000** (docs at http://localhost:8000/docs).

4. **View logs**

   ```bash
   docker compose logs -f backend
   ```

5. **Stop everything**

   ```bash
   docker compose down
   ```

   Data is kept in a Docker volume (`run-yeah-pgdata`). Use `docker compose down -v` to remove the volume and start with a fresh DB.

### Run only Postgres in Docker (app on your machine)

If you prefer to run the app locally with `python main.py` and use Docker only for Postgres:

1. Start only Postgres: `docker compose up -d postgres`
2. In `.env` set `DB_HOST=localhost`, `DB_PORT=5432`, `DB_USER=postgres`, `DB_PASS=postgres`, `DB_NAME=runyeah`, plus `GEMINI_API_KEY` and any other vars.
3. In the project: `python3 -m venv venv && source venv/bin/activate && pip install -e . && python main.py`

## Run Locally (without Docker Compose)

If you prefer to install PostgreSQL (with pgvector) yourself or run only the app in Docker:

- **Python:** 3.12+
- **PostgreSQL:** 16 recommended; install the [pgvector](https://github.com/pgvector/pgvector) extension.
- Create a database (e.g. `runyeah`) and set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DB_NAME` in `.env`.

Then:

```bash
cd run-yeah-be
python3 -m venv venv
source venv/bin/activate
pip install -e .
python main.py
```

Start the server (alternative)

```bash
uvicorn main:app --reload --port 8000
```
## Test APIs 

```bash
https://www.postman.com/test66-1494/workspace/habib-qureshi-public-workspace/collection/3348548-a131b711-dde9-40b4-8220-161fccbb671d
```

## Running on Docker

Build image

```bash
   docker build -t fastapibase .
```

Run container

```bash
  docker run -p 8000:8000 fastapibase
```

Run container in background

```bash
  docker run -d -p 8000:8000 fastapibase
```

Run container in background with env

```bash
  docker run -e VARIABLE=VALUE -d -p 8000:8000 fastapibase
```

## Custom logger output

![image](https://github.com/user-attachments/assets/add07161-523b-4969-8154-31c6cb421e97)

## Folder structure

![image](https://github.com/user-attachments/assets/090782e1-acc7-490b-9266-551b97c84884)

## Environment Variables

All environment variables are defined in `configs.py` with default values. For local Docker Compose setup, at minimum set:

| Variable | Description | Local Compose default |
|----------|-------------|------------------------|
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASS` | Database password | `postgres` (match `docker-compose.yml`) |
| `DB_NAME` | Database name | `runyeah` |
| `GEMINI_API_KEY` | Gemini API key (RAG/embeddings) | (required for RAG features) |

Others used by the app (see `configs.py`): `OPEN_END_POINTS`, `JWT_SECRET_KEY`, `JWT_REFRESH_SECRET_KEY`, `JWT_ALGORITHM`, `CORS_ORIGINS`, `ECHO_DB_LOGS`, `CHROMA_*`, `EMBEDDING_DIMENSION`, etc.

## Authors

- [@habibqureshi](https://github.com/habibqureshi)
