# Training Log

[![CI](https://github.com/ddiep2/traininglog/actions/workflows/ci.yml/badge.svg)](https://github.com/ddiep2/traininglog/actions/workflows/ci.yml)

Upload Garmin Connect run exports and see weekly mileage and pace trends on a dashboard.

## Run the backend

From the `backend` folder (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000. Check http://127.0.0.1:8000/health, or open http://127.0.0.1:8000/docs for the interactive API docs.

## Run everything with Docker

You need Docker Desktop running. From the project root, the first time only:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and set a real password. Start the backend and Postgres:

```powershell
docker compose up --build
```

The API is at http://127.0.0.1:8000/health and Postgres is on port 5432. Press Ctrl+C to stop, then remove the containers with:

```powershell
docker compose down
```

Your database data is kept in a Docker volume and survives `down`. Running `docker compose down -v` deletes the volume too, along with all of its data.

## Run the tests

From the `backend` folder, with the virtual environment activated:

```powershell
pytest
```
